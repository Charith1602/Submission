"""
Answer Generator Module
Uses LLM (Anthropic Claude) to generate answers from retrieved context
"""

import os
import re
from typing import Dict, List
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()


class AnswerGenerator:
    """Generates answers using Anthropic Claude API"""
    
    def __init__(self):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY not found in environment variables")
        
        self.client = Anthropic(api_key=api_key)
        self.model = "claude-3-haiku-20240307"  # Fast and cost-effective
    
    def generate_answer(
        self, 
        question: str, 
        context: str, 
        sources: List[str],
        question_id: str = None
    ) -> Dict[str, str]:
        """
        Generate answer from question and context
        Returns dict with 'answer', 'sources', 'reasoning'
        """
        
        # Build prompt
        prompt = f"""You are a helpful assistant answering questions about Butterbot AI Research, a fictional AI company.

Use the following context from company documents to answer the question. If the information is not in the context, say so clearly.

Context from documents:
{context}

Question: {question}

Instructions:
1. Answer the question accurately based on the provided context
2. If the question requires calculations, show your work
3. If information conflicts between sources, note this and explain which source you're using
4. Be specific and cite the source documents
5. If the answer requires synthesis across multiple documents, explain your reasoning

Answer:"""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=2000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            answer_text = message.content[0].text
            
            # Extract reasoning if present (look for reasoning section)
            reasoning = None
            if "Reasoning:" in answer_text or "reasoning:" in answer_text.lower():
                # Try to extract reasoning section
                parts = answer_text.split("Reasoning:", 1)
                if len(parts) > 1:
                    answer_text = parts[0].strip()
                    reasoning = parts[1].strip()
            
            # Clean up answer: replace multiple newlines with single newline
            cleaned_answer = re.sub(r'\n{3,}', '\n\n', answer_text.strip())
            
            return {
                'answer': cleaned_answer,
                'sources': sources,
                'reasoning': reasoning
            }
        
        except Exception as e:
            print(f"Error generating answer for {question_id}: {e}")
            return {
                'answer': f"Error generating answer: {str(e)}",
                'sources': sources,
                'reasoning': None
            }
    
    def generate_answer_with_reasoning(
        self,
        question: str,
        context: str,
        sources: List[str],
        question_id: str = None
    ) -> Dict[str, str]:
        """
        Generate answer with explicit reasoning section for complex questions
        """
        
        prompt = f"""You are a helpful assistant answering questions about Butterbot AI Research.

Context from documents:
{context}

Question: {question}

Provide your answer in the following format:

Answer: [Your answer here]

Reasoning: [Your step-by-step reasoning, especially for calculations or multi-step questions]
"""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=2000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            response = message.content[0].text
            
            # Parse answer and reasoning
            answer = response
            reasoning = None
            
            if "Answer:" in response:
                parts = response.split("Answer:", 1)
                if len(parts) > 1:
                    answer_section = parts[1]
                    if "Reasoning:" in answer_section:
                        answer_parts = answer_section.split("Reasoning:", 1)
                        answer = answer_parts[0].strip()
                        reasoning = answer_parts[1].strip()
                    else:
                        answer = answer_section.strip()
            
            # Clean up answer: replace multiple newlines with single newline
            cleaned_answer = re.sub(r'\n{3,}', '\n\n', answer)
            cleaned_reasoning = re.sub(r'\n{3,}', '\n\n', reasoning) if reasoning else None
            
            return {
                'answer': cleaned_answer,
                'sources': sources,
                'reasoning': cleaned_reasoning
            }
        
        except Exception as e:
            print(f"Error generating answer for {question_id}: {e}")
            return {
                'answer': f"Error: {str(e)}",
                'sources': sources,
                'reasoning': None
            }

