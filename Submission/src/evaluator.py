"""
Answer Quality Evaluation Module
Computes BLEU, ROUGE, and F1 scores for answer quality assessment
"""

import json
from typing import Dict, List, Optional
from collections import Counter
import re


class AnswerEvaluator:
    """Evaluates answer quality using BLEU, ROUGE, and F1 metrics"""
    
    def __init__(self):
        pass
    
    def _tokenize(self, text: str) -> List[str]:
        """Simple tokenization for metrics"""
        # Convert to lowercase and split on whitespace/punctuation
        text = text.lower()
        tokens = re.findall(r'\b\w+\b', text)
        return tokens
    
    def _get_ngrams(self, tokens: List[str], n: int) -> Counter:
        """Get n-grams from tokens"""
        ngrams = []
        for i in range(len(tokens) - n + 1):
            ngrams.append(tuple(tokens[i:i+n]))
        return Counter(ngrams)
    
    def compute_bleu(self, candidate: str, reference: str, max_n: int = 4) -> float:
        """
        Compute BLEU score (simplified version)
        BLEU measures n-gram precision between candidate and reference
        """
        candidate_tokens = self._tokenize(candidate)
        reference_tokens = self._tokenize(reference)
        
        if len(candidate_tokens) == 0:
            return 0.0
        
        # Compute precision for each n-gram order
        precisions = []
        for n in range(1, max_n + 1):
            candidate_ngrams = self._get_ngrams(candidate_tokens, n)
            reference_ngrams = self._get_ngrams(reference_tokens, n)
            
            if len(candidate_ngrams) == 0:
                precisions.append(0.0)
                continue
            
            # Count matches
            matches = sum(min(candidate_ngrams[ngram], reference_ngrams[ngram]) 
                         for ngram in candidate_ngrams)
            precision = matches / len(candidate_ngrams) if len(candidate_ngrams) > 0 else 0.0
            precisions.append(precision)
        
        # Brevity penalty
        if len(candidate_tokens) < len(reference_tokens):
            brevity_penalty = (len(candidate_tokens) / len(reference_tokens)) ** 0.5
        else:
            brevity_penalty = 1.0
        
        # Geometric mean of precisions
        if all(p > 0 for p in precisions):
            bleu = brevity_penalty * (precisions[0] * precisions[1] * precisions[2] * precisions[3]) ** 0.25
        else:
            bleu = 0.0
        
        return bleu
    
    def compute_rouge_l(self, candidate: str, reference: str) -> Dict[str, float]:
        """
        Compute ROUGE-L score (Longest Common Subsequence)
        Returns precision, recall, and F1
        """
        candidate_tokens = self._tokenize(candidate)
        reference_tokens = self._tokenize(reference)
        
        if len(candidate_tokens) == 0 or len(reference_tokens) == 0:
            return {'precision': 0.0, 'recall': 0.0, 'f1': 0.0}
        
        # Compute LCS length
        lcs_length = self._lcs_length(candidate_tokens, reference_tokens)
        
        precision = lcs_length / len(candidate_tokens) if len(candidate_tokens) > 0 else 0.0
        recall = lcs_length / len(reference_tokens) if len(reference_tokens) > 0 else 0.0
        
        if precision + recall > 0:
            f1 = 2 * precision * recall / (precision + recall)
        else:
            f1 = 0.0
        
        return {
            'precision': precision,
            'recall': recall,
            'f1': f1
        }
    
    def _lcs_length(self, seq1: List[str], seq2: List[str]) -> int:
        """Compute length of Longest Common Subsequence"""
        m, n = len(seq1), len(seq2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if seq1[i-1] == seq2[j-1]:
                    dp[i][j] = dp[i-1][j-1] + 1
                else:
                    dp[i][j] = max(dp[i-1][j], dp[i][j-1])
        
        return dp[m][n]
    
    def compute_f1(self, candidate: str, reference: str) -> float:
        """
        Compute F1 score based on token overlap
        F1 = 2 * (precision * recall) / (precision + recall)
        """
        candidate_tokens = set(self._tokenize(candidate))
        reference_tokens = set(self._tokenize(reference))
        
        if len(candidate_tokens) == 0 or len(reference_tokens) == 0:
            return 0.0
        
        # Compute overlap
        overlap = len(candidate_tokens & reference_tokens)
        
        precision = overlap / len(candidate_tokens) if len(candidate_tokens) > 0 else 0.0
        recall = overlap / len(reference_tokens) if len(reference_tokens) > 0 else 0.0
        
        if precision + recall > 0:
            f1 = 2 * precision * recall / (precision + recall)
        else:
            f1 = 0.0
        
        return f1
    
    def evaluate_answers(
        self, 
        answers: List[Dict], 
        reference_answers: Optional[List[Dict]] = None
    ) -> Dict:
        """
        Evaluate answer quality
        If reference_answers provided, compares against them
        Otherwise, computes quality metrics based on answer characteristics
        """
        if reference_answers:
            return self._evaluate_with_reference(answers, reference_answers)
        else:
            return self._evaluate_quality_metrics(answers)
    
    def _evaluate_with_reference(
        self, 
        answers: List[Dict], 
        reference_answers: List[Dict]
    ) -> Dict:
        """Evaluate answers against reference answers"""
        # Create lookup by question_id
        ref_dict = {ref['question_id']: ref for ref in reference_answers}
        
        scores = {
            'bleu': [],
            'rouge_l_precision': [],
            'rouge_l_recall': [],
            'rouge_l_f1': [],
            'f1': []
        }
        
        matched = 0
        for answer in answers:
            qid = answer.get('question_id', '')
            if qid in ref_dict:
                ref_answer = ref_dict[qid].get('answer', '')
                cand_answer = answer.get('answer', '')
                
                if ref_answer and cand_answer:
                    # Compute metrics
                    bleu = self.compute_bleu(cand_answer, ref_answer)
                    rouge = self.compute_rouge_l(cand_answer, ref_answer)
                    f1 = self.compute_f1(cand_answer, ref_answer)
                    
                    scores['bleu'].append(bleu)
                    scores['rouge_l_precision'].append(rouge['precision'])
                    scores['rouge_l_recall'].append(rouge['recall'])
                    scores['rouge_l_f1'].append(rouge['f1'])
                    scores['f1'].append(f1)
                    matched += 1
        
        # Compute averages
        results = {
            'total_questions': len(answers),
            'matched_references': matched,
            'average_bleu': sum(scores['bleu']) / len(scores['bleu']) if scores['bleu'] else 0.0,
            'average_rouge_l_precision': sum(scores['rouge_l_precision']) / len(scores['rouge_l_precision']) if scores['rouge_l_precision'] else 0.0,
            'average_rouge_l_recall': sum(scores['rouge_l_recall']) / len(scores['rouge_l_recall']) if scores['rouge_l_recall'] else 0.0,
            'average_rouge_l_f1': sum(scores['rouge_l_f1']) / len(scores['rouge_l_f1']) if scores['rouge_l_f1'] else 0.0,
            'average_f1': sum(scores['f1']) / len(scores['f1']) if scores['f1'] else 0.0,
            'scores_by_question': []
        }
        
        # Add per-question scores
        for answer in answers:
            qid = answer.get('question_id', '')
            if qid in ref_dict:
                ref_answer = ref_dict[qid].get('answer', '')
                cand_answer = answer.get('answer', '')
                
                if ref_answer and cand_answer:
                    bleu = self.compute_bleu(cand_answer, ref_answer)
                    rouge = self.compute_rouge_l(cand_answer, ref_answer)
                    f1 = self.compute_f1(cand_answer, ref_answer)
                    
                    results['scores_by_question'].append({
                        'question_id': qid,
                        'bleu': bleu,
                        'rouge_l_f1': rouge['f1'],
                        'f1': f1
                    })
        
        return results
    
    def _evaluate_quality_metrics(self, answers: List[Dict]) -> Dict:
        """Evaluate answer quality without reference (intrinsic metrics)"""
        metrics = {
            'total_questions': len(answers),
            'average_answer_length': 0,
            'average_sources_count': 0,
            'answers_with_reasoning': 0,
            'answers_without_sources': 0,
            'quality_distribution': {
                'short_answers': 0,  # < 50 words
                'medium_answers': 0,  # 50-200 words
                'long_answers': 0  # > 200 words
            }
        }
        
        total_length = 0
        total_sources = 0
        
        for answer in answers:
            answer_text = answer.get('answer', '')
            sources = answer.get('sources', [])
            reasoning = answer.get('reasoning')
            
            # Answer length
            word_count = len(answer_text.split())
            total_length += word_count
            
            if word_count < 50:
                metrics['quality_distribution']['short_answers'] += 1
            elif word_count <= 200:
                metrics['quality_distribution']['medium_answers'] += 1
            else:
                metrics['quality_distribution']['long_answers'] += 1
            
            # Sources
            total_sources += len(sources)
            if len(sources) == 0:
                metrics['answers_without_sources'] += 1
            
            # Reasoning
            if reasoning:
                metrics['answers_with_reasoning'] += 1
        
        metrics['average_answer_length'] = total_length / len(answers) if answers else 0
        metrics['average_sources_count'] = total_sources / len(answers) if answers else 0
        
        return metrics
    
    def compare_answer_sets(
        self, 
        answers1: List[Dict], 
        answers2: List[Dict],
        label1: str = "Set 1",
        label2: str = "Set 2"
    ) -> Dict:
        """Compare two sets of answers"""
        # Create lookup by question_id
        dict1 = {ans['question_id']: ans for ans in answers1}
        dict2 = {ans['question_id']: ans for ans in answers2}
        
        comparison = {
            'total_questions': len(answers1),
            'matched_questions': 0,
            'average_bleu': 0.0,
            'average_rouge_l_f1': 0.0,
            'average_f1': 0.0,
            'comparison_by_question': []
        }
        
        bleu_scores = []
        rouge_f1_scores = []
        f1_scores = []
        
        for qid in dict1:
            if qid in dict2:
                ans1 = dict1[qid].get('answer', '')
                ans2 = dict2[qid].get('answer', '')
                
                if ans1 and ans2:
                    bleu = self.compute_bleu(ans1, ans2)
                    rouge = self.compute_rouge_l(ans1, ans2)
                    f1 = self.compute_f1(ans1, ans2)
                    
                    bleu_scores.append(bleu)
                    rouge_f1_scores.append(rouge['f1'])
                    f1_scores.append(f1)
                    
                    comparison['comparison_by_question'].append({
                        'question_id': qid,
                        'bleu': bleu,
                        'rouge_l_f1': rouge['f1'],
                        'f1': f1
                    })
                    comparison['matched_questions'] += 1
        
        if bleu_scores:
            comparison['average_bleu'] = sum(bleu_scores) / len(bleu_scores)
            comparison['average_rouge_l_f1'] = sum(rouge_f1_scores) / len(rouge_f1_scores)
            comparison['average_f1'] = sum(f1_scores) / len(f1_scores)
        
        return comparison

