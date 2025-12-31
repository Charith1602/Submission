"""
Process Questions Module
Main script to process all 50 questions and generate answers
"""

import json
import os
from pathlib import Path
from typing import List, Dict
try:
    from .document_loader import DocumentLoader
    from .vector_store import VectorStore
    from .retriever import Retriever
    from .answer_generator import AnswerGenerator
except ImportError:
    from document_loader import DocumentLoader
    from vector_store import VectorStore
    from retriever import Retriever
    from answer_generator import AnswerGenerator


class QuestionProcessor:
    """Processes all questions and generates answers"""
    
    def __init__(self, dataset_path: str = "../../dataset", rebuild_vector_store: bool = False):
        self.dataset_path = dataset_path
        self.rebuild_vector_store = rebuild_vector_store
        
        # Initialize components
        print("Initializing components...")
        self.loader = DocumentLoader(dataset_path)
        self.vector_store = VectorStore()
        self.retriever = Retriever(self.vector_store)
        self.answer_generator = AnswerGenerator()
        
        # Build vector store if needed
        if rebuild_vector_store or self.vector_store.get_collection_count() == 0:
            print("Building vector store...")
            self._build_vector_store()
        else:
            print(f"Using existing vector store with {self.vector_store.get_collection_count()} chunks")
    
    def _build_vector_store(self):
        """Load all documents and build vector store"""
        documents = self.loader.load_all_documents()
        self.vector_store.add_documents(documents, self.loader.chunk_text)
    
    def process_question(self, question_id: str, question: str) -> Dict:
        """Process a single question and return answer"""
        print(f"\nProcessing {question_id}: {question[:60]}...")
        
        # Retrieve relevant context
        results = self.retriever.retrieve(question, n_results=5)
        
        if not results:
            return {
                'question_id': question_id,
                'answer': "No relevant documents found.",
                'sources': [],
                'reasoning': None
            }
        
        # Format context
        context, sources = self.retriever.format_context(results)
        
        # Determine if question needs explicit reasoning
        complex_keywords = ['calculate', 'analyze', 'trace', 'verify', 'synthesize', 
                           'construct', 'map', 'evaluate', 'show your', 'total', 'average']
        needs_reasoning = any(keyword in question.lower() for keyword in complex_keywords)
        
        # Generate answer
        if needs_reasoning:
            result = self.answer_generator.generate_answer_with_reasoning(
                question, context, sources, question_id
            )
        else:
            result = self.answer_generator.generate_answer(
                question, context, sources, question_id
            )
        
        result['question_id'] = question_id
        return result
    
    def process_all_questions(self, questions_file: str = "../../questions.json") -> List[Dict]:
        """Process all questions from questions.json"""
        # Load questions
        with open(questions_file, 'r') as f:
            data = json.load(f)
        
        questions = data['questions']
        print(f"\nProcessing {len(questions)} questions...")
        
        answers = []
        for i, q in enumerate(questions, 1):
            print(f"\n[{i}/{len(questions)}] Processing {q['id']}...")
            answer = self.process_question(q['id'], q['question'])
            answers.append(answer)
        
        return answers


def main():
    """Main entry point"""
    import sys
    
    # Check if we should rebuild vector store
    rebuild = '--rebuild' in sys.argv
    
    processor = QuestionProcessor(rebuild_vector_store=rebuild)
    answers = processor.process_all_questions()
    
    # Save answers
    output_file = "../answers.json"
    with open(output_file, 'w') as f:
        json.dump(answers, f, indent=2)
    
    print(f"\n✓ Processed {len(answers)} questions")
    print(f"✓ Answers saved to {output_file}")


if __name__ == "__main__":
    main()

