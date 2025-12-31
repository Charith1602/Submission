"""
Standalone script to evaluate answers using BLEU, ROUGE, and F1 scores
Can compare current answers with reference answers or previous answer sets
"""

import json
import sys
from pathlib import Path
from evaluator import AnswerEvaluator


def main():
    """Evaluate answers"""
    evaluator = AnswerEvaluator()
    
    # Load current answers
    answers_file = "../answers.json"
    if len(sys.argv) > 1:
        answers_file = sys.argv[1]
    
    if not Path(answers_file).exists():
        print(f"Error: {answers_file} not found")
        return
    
    with open(answers_file, 'r') as f:
        data = json.load(f)
        answers = data.get('answers', [])
    
    print(f"Loaded {len(answers)} answers from {answers_file}")
    
    # Check if reference answers provided
    reference_file = None
    if len(sys.argv) > 2:
        reference_file = sys.argv[2]
    
    if reference_file and Path(reference_file).exists():
        # Compare with reference answers
        print(f"\nComparing with reference answers from {reference_file}...")
        with open(reference_file, 'r') as f:
            ref_data = json.load(f)
            reference_answers = ref_data.get('answers', [])
        
        results = evaluator.evaluate_answers(answers, reference_answers)
        
        print(f"\n{'=' * 60}")
        print("Evaluation Results (vs Reference Answers)")
        print(f"{'=' * 60}")
        print(f"Total questions: {results['total_questions']}")
        print(f"Matched references: {results['matched_references']}")
        print(f"\nAverage Scores:")
        print(f"  BLEU: {results['average_bleu']:.4f}")
        print(f"  ROUGE-L Precision: {results['average_rouge_l_precision']:.4f}")
        print(f"  ROUGE-L Recall: {results['average_rouge_l_recall']:.4f}")
        print(f"  ROUGE-L F1: {results['average_rouge_l_f1']:.4f}")
        print(f"  F1 Score: {results['average_f1']:.4f}")
        
        # Save detailed results
        output_file = "../evaluation_results.json"
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"\n✓ Detailed results saved to {output_file}")
        
    else:
        # Intrinsic quality metrics
        print("\nComputing intrinsic quality metrics...")
        results = evaluator._evaluate_quality_metrics(answers)
        
        print(f"\n{'=' * 60}")
        print("Answer Quality Metrics")
        print(f"{'=' * 60}")
        print(f"Total questions: {results['total_questions']}")
        print(f"Average answer length: {results['average_answer_length']:.1f} words")
        print(f"Average sources per answer: {results['average_sources_count']:.2f}")
        print(f"Answers with reasoning: {results['answers_with_reasoning']}")
        print(f"Answers without sources: {results['answers_without_sources']}")
        print(f"\nAnswer Length Distribution:")
        print(f"  Short (< 50 words): {results['quality_distribution']['short_answers']}")
        print(f"  Medium (50-200 words): {results['quality_distribution']['medium_answers']}")
        print(f"  Long (> 200 words): {results['quality_distribution']['long_answers']}")
        
        # Save results
        output_file = "../evaluation_results.json"
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"\n✓ Results saved to {output_file}")


if __name__ == "__main__":
    main()

