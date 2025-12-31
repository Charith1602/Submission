"""
Retriever Module
Handles retrieval of relevant documents for questions
Uses hybrid retrieval: semantic search + keyword matching
Includes query routing and multi-step retrieval for complex questions
"""

from typing import List, Dict, Tuple
import re
try:
    from .vector_store import VectorStore
    from .config import Config
except ImportError:
    from vector_store import VectorStore
    from config import Config


class Retriever:
    """Retrieves relevant document chunks for questions using hybrid approach"""
    
    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store
    
    def _classify_question_type(self, question: str) -> str:
        """Classify question type to adjust retrieval strategy"""
        question_lower = question.lower()
        
        # Calculation questions
        if any(word in question_lower for word in ['calculate', 'total', 'average', 'sum', 'how many']):
            return 'calculation'
        
        # Timeline questions
        if any(word in question_lower for word in ['when', 'timeline', 'trace', 'history', 'date']):
            return 'timeline'
        
        # List questions
        if any(word in question_lower for word in ['list', 'all', 'which', 'what are']):
            return 'list'
        
        # Analysis questions
        if any(word in question_lower for word in ['analyze', 'evaluate', 'synthesize', 'relationship']):
            return 'analysis'
        
        # Fact lookup
        return 'fact'
    
    def _extract_keywords(self, question: str) -> List[str]:
        """Extract important keywords from question for keyword matching"""
        # Remove common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
                     'of', 'with', 'by', 'what', 'who', 'when', 'where', 'why', 'how', 'is', 
                     'are', 'was', 'were', 'do', 'does', 'did', 'has', 'have', 'had'}
        
        # Extract words (alphanumeric + hyphens)
        words = re.findall(r'\b[\w-]+\b', question.lower())
        keywords = [w for w in words if w not in stop_words and len(w) > 2]
        
        # Prioritize capitalized words (likely names/entities)
        capitalized = re.findall(r'\b[A-Z][a-z]+\b', question)
        keywords.extend([w.lower() for w in capitalized])
        
        return list(set(keywords))  # Remove duplicates
    
    def _keyword_match_score(self, text: str, keywords: List[str]) -> float:
        """Calculate keyword match score for a text chunk"""
        text_lower = text.lower()
        matches = sum(1 for keyword in keywords if keyword in text_lower)
        return matches / len(keywords) if keywords else 0.0
    
    def _prioritize_sources(self, results: List[Dict], question_type: str) -> List[Dict]:
        """Prioritize results based on source type and question type"""
        # Adjust source priorities based on question type
        source_priority_map = Config.SOURCE_PRIORITIES.copy()
        
        if question_type == 'calculation':
            source_priority_map['financial'] = 4  # Boost financial docs
        elif question_type == 'timeline':
            source_priority_map['news-media'] = 2.5  # Boost news/media for dates
            source_priority_map['corporate'] = 2.5
        elif question_type == 'analysis':
            source_priority_map['research'] = 3  # Boost research docs
        
        # Apply source priority boost to scores
        for result in results:
            source = result.get('source', '')
            priority = 1.0
            
            for source_type, priority_value in source_priority_map.items():
                if source_type in source.lower():
                    priority = priority_value
                    break
            
            # Boost hybrid score by source priority
            result['hybrid_score'] *= (1.0 + priority * 0.1)  # Small boost
        
        return results
    
    def retrieve(self, question: str, n_results: int = None) -> List[Dict]:
        """
        Hybrid retrieval with query routing and source prioritization
        Returns list of dicts with 'content', 'source', 'distance'
        """
        if n_results is None:
            n_results = Config.TOP_K_RETRIEVAL
        
        # Classify question type
        question_type = self._classify_question_type(question)
        
        # Get semantic search results (get more than needed for re-ranking)
        semantic_results = self.vector_store.search(question, n_results=n_results * 2)
        
        if not semantic_results:
            return []
        
        # Extract keywords from question
        keywords = self._extract_keywords(question)
        
        # Combine semantic similarity with keyword matching
        scored_results = []
        for result in semantic_results:
            semantic_score = 1.0 - result.get('distance', 0.5)  # Convert distance to similarity
            keyword_score = self._keyword_match_score(result['content'], keywords)
            
            # Hybrid score: configurable weights
            hybrid_score = Config.SEMANTIC_WEIGHT * semantic_score + Config.KEYWORD_WEIGHT * keyword_score
            
            scored_results.append({
                **result,
                'hybrid_score': hybrid_score,
                'semantic_score': semantic_score,
                'keyword_score': keyword_score
            })
        
        # Apply source prioritization
        scored_results = self._prioritize_sources(scored_results, question_type)
        
        # Sort by hybrid score and return top n_results
        scored_results.sort(key=lambda x: x['hybrid_score'], reverse=True)
        return scored_results[:n_results]
    
    def retrieve_multi_step(self, question: str, max_steps: int = 2) -> List[Dict]:
        """
        Multi-step retrieval for complex questions
        Step 1: Initial retrieval
        Step 2: Extract entities and search for related content
        """
        # Step 1: Initial retrieval
        initial_results = self.retrieve(question, n_results=Config.TOP_K_MULTI_STEP)
        
        if max_steps == 1 or not initial_results:
            return initial_results
        
        # Step 2: Extract key entities/terms from initial results and question
        # Simple approach: extract capitalized words and numbers
        all_text = question + " " + " ".join([r['content'] for r in initial_results])
        entities = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', all_text)
        numbers = re.findall(r'\b\d+[KM]?\b', all_text)  # Numbers with optional K/M suffix
        
        # Search for related content using extracted entities
        if entities:
            # Use most common entities for additional search
            entity_queries = list(set(entities[:3]))  # Top 3 unique entities
            
            additional_results = []
            for entity in entity_queries:
                entity_results = self.retrieve(entity, n_results=2)
                additional_results.extend(entity_results)
            
            # Combine and deduplicate
            seen_sources = set(r['source'] for r in initial_results)
            for result in additional_results:
                if result['source'] not in seen_sources:
                    initial_results.append(result)
                    seen_sources.add(result['source'])
        
        # Return top results
        return initial_results[:Config.TOP_K_RETRIEVAL]
    
    def format_context(self, results: List[Dict]) -> tuple[str, List[str]]:
        """
        Format retrieved results into context string and source list
        Returns: (context_string, list_of_sources)
        """
        context_parts = []
        sources = []
        
        for i, result in enumerate(results, 1):
            content = result['content']
            source = result['source']
            
            context_parts.append(f"[Source {i}: {source}]\n{content}\n")
            
            # Track unique sources
            if source not in sources:
                sources.append(source)
        
        context = "\n---\n".join(context_parts)
        return context, sources

