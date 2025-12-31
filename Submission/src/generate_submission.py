"""
Generate Submission Module
Formats answers into the required submission JSON format
"""

import json
import os
from datetime import date
from typing import List, Dict
from pathlib import Path


def generate_submission_json(
    answers: List[Dict],
    candidate_name: str = None,
    email: str = None
) -> Dict:
    """
    Format answers into the required submission format
    
    Required format:
    {
        "candidate_name": "Your Name",
        "submission_date": "2025-MM-DD",
        "email": "your.email@example.com",
        "answers": [
            {
                "question_id": "Q001",
                "answer": "Your answer here",
                "sources": ["corporate/about.html", "corporate/values.md"],
                "reasoning": "(Optional) Explain your approach"
            }
        ]
    }
    """
    
    # Get candidate info from environment or use defaults
    if not candidate_name:
        candidate_name = os.getenv("CANDIDATE_NAME", "Your Name")
    if not email:
        email = os.getenv("CANDIDATE_EMAIL", "your.email@example.com")
    
    # Format answers
    formatted_answers = []
    for answer in answers:
        formatted_answer = {
            "question_id": answer.get("question_id", ""),
            "answer": answer.get("answer", ""),
            "sources": answer.get("sources", [])
        }
        
        # Add reasoning if present
        if answer.get("reasoning"):
            formatted_answer["reasoning"] = answer["reasoning"]
        
        formatted_answers.append(formatted_answer)
    
    # Create submission
    submission = {
        "candidate_name": candidate_name,
        "submission_date": date.today().isoformat(),
        "email": email,
        "answers": formatted_answers
    }
    
    return submission


def load_answers_from_file(answers_file: str) -> List[Dict]:
    """Load answers from a JSON file"""
    with open(answers_file, 'r') as f:
        return json.load(f)


def save_submission(submission: Dict, output_file: str = "../answers.json"):
    """Save submission to JSON file"""
    with open(output_file, 'w') as f:
        json.dump(submission, f, indent=2)
    print(f"✓ Submission saved to {output_file}")


def main():
    """Main entry point"""
    import sys
    
    # Load answers
    answers_file = "../answers.json"
    if len(sys.argv) > 1:
        answers_file = sys.argv[1]
    
    if not os.path.exists(answers_file):
        print(f"Error: {answers_file} not found")
        print("Please run process_questions.py first to generate answers")
        return
    
    answers = load_answers_from_file(answers_file)
    
    # Generate submission
    submission = generate_submission_json(answers)
    
    # Save
    output_file = "../answers.json"
    save_submission(submission, output_file)
    
    # Validate
    print(f"\n✓ Generated submission with {len(submission['answers'])} answers")
    print(f"✓ Candidate: {submission['candidate_name']}")
    print(f"✓ Date: {submission['submission_date']}")


if __name__ == "__main__":
    main()

