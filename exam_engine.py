"""
Business logic for the exam engine.
Handles MCQ selection, attempt management, and answer evaluation.
"""
from sqlalchemy.orm import Session
from sqlalchemy import func
import models
from datetime import datetime
from typing import List, Optional, Dict
import random


class ExamEngine:
    """Core exam engine logic."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def start_attempt(
        self, 
        subject_id: Optional[int] = None,
        num_questions: int = 10,
        topic_ids: Optional[List[int]] = None
    ) -> Dict:
        """
        Start a new exam attempt.
        
        Returns:
            Dict with attempt_id, total_questions, start_time, and selected MCQ IDs
        """
        # Build query for MCQ selection
        query = self.db.query(models.MCQ)
        
        # Filter by subject (via topic relationship)
        if subject_id:
            query = query.join(models.Topic).filter(models.Topic.subject_id == subject_id)
        
        # Filter by specific topics
        if topic_ids:
            query = query.filter(models.MCQ.topic_id.in_(topic_ids))
        
        # Get all matching MCQs
        available_mcqs = query.all()
        
        if not available_mcqs:
            raise ValueError("No MCQs found matching the criteria")
        
        # Randomly select MCQs
        num_to_select = min(num_questions, len(available_mcqs))
        selected_mcqs = random.sample(available_mcqs, num_to_select)
        selected_mcq_ids = [mcq.id for mcq in selected_mcqs]
        
        # Create attempt record
        attempt = models.Attempt(
            start_time=datetime.utcnow().isoformat(),
            end_time=None
        )
        self.db.add(attempt)
        self.db.commit()
        self.db.refresh(attempt)
        
        return {
            "attempt_id": attempt.id,
            "total_questions": num_to_select,
            "start_time": attempt.start_time,
            "mcq_ids": selected_mcq_ids
        }
    
    def get_next_mcq(self, attempt_id: int, mcq_ids: List[int]) -> Optional[Dict]:
        """
        Get the next unanswered MCQ for an attempt.
        
        Args:
            attempt_id: ID of the current attempt
            mcq_ids: List of MCQ IDs for this attempt
        
        Returns:
            Dict with MCQ data or None if all answered
        """
        # Get already answered MCQ IDs
        answered_mcq_ids = [
            r.mcq_id for r in 
            self.db.query(models.Response.mcq_id)
            .filter(models.Response.attempt_id == attempt_id)
            .all()
        ]
        
        # Find next unanswered MCQ
        for mcq_id in mcq_ids:
            if mcq_id not in answered_mcq_ids:
                mcq = self.db.query(models.MCQ).filter(models.MCQ.id == mcq_id).first()
                if mcq:
                    # Calculate question number
                    question_number = len(answered_mcq_ids) + 1
                    
                    return {
                        "mcq_id": mcq.id,
                        "question_number": question_number,
                        "total_questions": len(mcq_ids),
                        "question_text": mcq.question_text,
                        "options": [
                            {"index": i, "text": opt["text"]}
                            for i, opt in enumerate(mcq.options)
                        ],
                        "type": mcq.type,
                        "topic": mcq.topic.name if mcq.topic else "General"
                    }
        
        return None  # All questions answered
    
    def submit_answer(
        self, 
        attempt_id: int, 
        mcq_id: int, 
        selected_option_index: int
    ) -> Dict:
        """
        Submit an answer and get immediate feedback.
        
        Returns:
            Dict with correctness and explanations
        """
        # Validate attempt exists
        attempt = self.db.query(models.Attempt).filter(models.Attempt.id == attempt_id).first()
        if not attempt:
            raise ValueError(f"Attempt {attempt_id} not found")
        
        # Validate MCQ exists
        mcq = self.db.query(models.MCQ).filter(models.MCQ.id == mcq_id).first()
        if not mcq:
            raise ValueError(f"MCQ {mcq_id} not found")
        
        # Check if already answered
        existing_response = self.db.query(models.Response).filter(
            models.Response.attempt_id == attempt_id,
            models.Response.mcq_id == mcq_id
        ).first()
        
        if existing_response:
            raise ValueError("This question has already been answered")
        
        # Evaluate answer
        is_correct = (selected_option_index == mcq.correct_option_index)
        
        # Create response record
        response = models.Response(
            attempt_id=attempt_id,
            mcq_id=mcq_id,
            selected_option_index=selected_option_index,
            is_correct=1 if is_correct else 0
        )
        self.db.add(response)
        self.db.commit()
        
        # Prepare explanation
        selected_explanation = mcq.options[selected_option_index]["explanation"]
        
        return {
            "is_correct": is_correct,
            "correct_option_index": mcq.correct_option_index,
            "explanation": {
                "selected": selected_explanation,
                "all_options": [
                    {
                        "index": i,
                        "text": opt["text"],
                        "explanation": opt["explanation"]
                    }
                    for i, opt in enumerate(mcq.options)
                ]
            }
        }
    
    def get_attempt_summary(self, attempt_id: int) -> Dict:
        """
        Get comprehensive summary of an attempt.
        
        Returns:
            Dict with overall stats, topic-wise performance, and all responses
        """
        # Get attempt
        attempt = self.db.query(models.Attempt).filter(models.Attempt.id == attempt_id).first()
        if not attempt:
            raise ValueError(f"Attempt {attempt_id} not found")
        
        # Get all responses
        responses = self.db.query(models.Response).filter(
            models.Response.attempt_id == attempt_id
        ).all()
        
        if not responses:
            return {
                "attempt_id": attempt_id,
                "start_time": attempt.start_time,
                "end_time": attempt.end_time,
                "total_questions": 0,
                "answered_questions": 0,
                "correct_answers": 0,
                "accuracy": 0.0,
                "topic_wise_performance": [],
                "responses": []
            }
        
        # Mark attempt as ended if not already
        if not attempt.end_time:
            attempt.end_time = datetime.utcnow().isoformat()
            self.db.commit()
        
        # Calculate overall stats
        total_questions = len(responses)
        correct_answers = sum(1 for r in responses if r.is_correct)
        accuracy = (correct_answers / total_questions * 100) if total_questions > 0 else 0.0
        
        # Calculate topic-wise performance
        topic_stats = {}
        for response in responses:
            mcq = response.mcq
            topic_name = mcq.topic.name if mcq.topic else "General"
            
            if topic_name not in topic_stats:
                topic_stats[topic_name] = {"total": 0, "correct": 0}
            
            topic_stats[topic_name]["total"] += 1
            if response.is_correct:
                topic_stats[topic_name]["correct"] += 1
        
        topic_wise_performance = [
            {
                "topic": topic,
                "total": stats["total"],
                "correct": stats["correct"],
                "accuracy": round((stats["correct"] / stats["total"] * 100), 1)
            }
            for topic, stats in topic_stats.items()
        ]
        
        # Prepare response details
        response_details = []
        for i, response in enumerate(responses, 1):
            mcq = response.mcq
            response_details.append({
                "question_number": i,
                "mcq_id": mcq.id,
                "question_text": mcq.question_text,
                "selected_option": response.selected_option_index,
                "correct_option": mcq.correct_option_index,
                "is_correct": bool(response.is_correct),
                "topic": mcq.topic.name if mcq.topic else "General"
            })
        
        return {
            "attempt_id": attempt_id,
            "start_time": attempt.start_time,
            "end_time": attempt.end_time,
            "total_questions": total_questions,
            "answered_questions": total_questions,
            "correct_answers": correct_answers,
            "accuracy": round(accuracy, 1),
            "topic_wise_performance": topic_wise_performance,
            "responses": response_details
        }
