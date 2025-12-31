"""
Main Entry Point
Orchestrates the entire process: load documents, build vector store, process questions, generate submission
"""

import json
import os
import sys
from pathlib import Path
from datetime import date

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from document_loader import DocumentLoader
from vector_store import VectorStore
from retriever import Retriever
from answer_generator import AnswerGenerator
from generate_submission import generate_submission_json
from evaluator import AnswerEvaluator


def main():
    """Main execution flow"""
    print("=" * 60)
    print("Butterbot AI Research - Question Answering System")
    print("=" * 60)
    
    # Configuration
    dataset_path = "../../dataset"
    questions_file = "../../questions.json"
    output_file = "../answers.json"
    
    # Step 1: Initialize components
    print("\n[Step 1/5] Initializing components...")
    loader = DocumentLoader(dataset_path)
    vector_store = VectorStore()
    retriever = Retriever(vector_store)
    answer_generator = AnswerGenerator()
    
    # Step 2: Build vector store (if needed)
    print("\n[Step 2/5] Checking vector store...")
    if vector_store.get_collection_count() == 0:
        print("Vector store is empty. Building from documents...")
        documents = loader.load_all_documents()
        vector_store.add_documents(documents, loader.chunk_text)
        print(f"✓ Vector store built with {vector_store.get_collection_count()} chunks")
    else:
        print(f"✓ Using existing vector store with {vector_store.get_collection_count()} chunks")
    
    # Step 3: Load questions
    print("\n[Step 3/5] Loading questions...")
    with open(questions_file, 'r') as f:
        questions_data = json.load(f)
    
    questions = questions_data['questions']
    print(f"✓ Loaded {len(questions)} questions")
    
    # Step 4: Process questions
    print("\n[Step 4/5] Processing questions...")
    answers = []
    
    for i, q in enumerate(questions, 1):
        question_id = q['id']
        question = q['question']
        
        print(f"\n[{i}/{len(questions)}] {question_id}: {question[:60]}...")
        
        # Retrieve relevant context
        results = retriever.retrieve(question, n_results=5)
        
        if not results:
            answer_data = {
                'question_id': question_id,
                'answer': "No relevant documents found.",
                'sources': [],
                'reasoning': None
            }
        else:
            # Format context
            context, sources = retriever.format_context(results)
            
            # Determine if question needs explicit reasoning or multi-step retrieval
            complex_keywords = ['calculate', 'analyze', 'trace', 'verify', 'synthesize', 
                               'construct', 'map', 'evaluate', 'show your', 'total', 'average']
            needs_reasoning = any(keyword in question.lower() for keyword in complex_keywords)
            needs_multi_step = any(keyword in question.lower() for keyword in 
                                  ['trace', 'timeline', 'analyze', 'relationship', 'synthesize'])
            
            # Use multi-step retrieval for complex questions
            if needs_multi_step:
                results = retriever.retrieve_multi_step(question, max_steps=2)
                context, sources = retriever.format_context(results)
            
            # Generate answer
            if needs_reasoning:
                result = answer_generator.generate_answer_with_reasoning(
                    question, context, sources, question_id
                )
            else:
                result = answer_generator.generate_answer(
                    question, context, sources, question_id
                )
            
            answer_data = {
                'question_id': question_id,
                'answer': result['answer'],
                'sources': result['sources'],
                'reasoning': result.get('reasoning')
            }
        
        answers.append(answer_data)
        print(f"  ✓ Answer generated")
    
    # Step 5: Generate submission JSON
    print("\n[Step 5/5] Generating submission...")
    
    # Get candidate info
    candidate_name = os.getenv("CANDIDATE_NAME", "Your Name")
    email = os.getenv("CANDIDATE_EMAIL", "your.email@example.com")
    
    submission = generate_submission_json(answers, candidate_name, email)
    
    # Save submission
    with open(output_file, 'w') as f:
        json.dump(submission, f, indent=2)
    
    # Step 6: Evaluate answer quality
    print("\n[Step 6/6] Evaluating answer quality...")
    evaluator = AnswerEvaluator()
    quality_metrics = evaluator._evaluate_quality_metrics(answers)
    
    # Save evaluation results
    eval_output_file = "../evaluation_results.json"
    with open(eval_output_file, 'w') as f:
        json.dump(quality_metrics, f, indent=2)
    
    print(f"\n{'=' * 60}")
    print("✓ COMPLETE!")
    print(f"{'=' * 60}")
    print(f"✓ Processed {len(answers)} questions")
    print(f"✓ Submission saved to: {output_file}")
    print(f"✓ Candidate: {submission['candidate_name']}")
    print(f"✓ Date: {submission['submission_date']}")
    print(f"\n📊 Answer Quality Metrics:")
    print(f"  • Average answer length: {quality_metrics['average_answer_length']:.1f} words")
    print(f"  • Average sources per answer: {quality_metrics['average_sources_count']:.2f}")
    print(f"  • Answers with reasoning: {quality_metrics['answers_with_reasoning']}/{quality_metrics['total_questions']}")
    print(f"  • Answers without sources: {quality_metrics['answers_without_sources']}")
    print(f"✓ Evaluation results saved to: {eval_output_file}")
    print(f"\nNext steps:")
    print(f"  1. Review {output_file}")
    print(f"  2. Check evaluation results in {eval_output_file}")
    print(f"  3. Update candidate_name and email if needed")


if __name__ == "__main__":
    # Check for rebuild flag
    rebuild = '--rebuild' in sys.argv
    
    if rebuild:
        print("Rebuild flag detected. Vector store will be rebuilt.")
        # Delete existing vector store
        import shutil
        chroma_dir = "./chroma_db"
        if os.path.exists(chroma_dir):
            shutil.rmtree(chroma_dir)
            print(f"Removed existing vector store at {chroma_dir}")
    
    main()

