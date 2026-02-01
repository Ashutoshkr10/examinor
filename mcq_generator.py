import os
import json
import google.generativeai as genai
from sqlalchemy.orm import Session
from database import SessionLocal
import models
from typing import List, Optional

class MCQGenerator:
    def __init__(self, model_name: str = "gemini-2.5-flash"):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY is not set.")
        genai.configure(api_key=api_key)
        # for m in genai.list_models():
        #     print(m.name)
        self.model = genai.GenerativeModel(model_name)
        # Configure generation config for JSON response
        self.generation_config = genai.types.GenerationConfig(
            response_mime_type="application/json"
        )

    def generate_mcqs(self, text_chunk: str, num_questions: int = 3) -> List[dict]:
        """
        Generates MCQs from a text chunk.
        Returns a list of dictionaries representing the MCQs.
        """
        prompt = f"""
        You are an expert examiner creating high-quality, exam-grade Multiple Choice Questions (MCQs) for the West Bengal Civil Service (WBCS) exam.
        Based strictly on the provided text, generate {num_questions} MCQs.

        The questions should be conceptual or factual, matching the difficulty of civil service prelims.
        
        Output valid JSON with this schema:
        [
            {{
                "question_text": "The prompt or question stem.",
                "options": [
                    {{ "text": "Option A text", "explanation": "Why this is correct or incorrect." }},
                    {{ "text": "Option B text", "explanation": "Why this is correct or incorrect." }},
                    {{ "text": "Option C text", "explanation": "Why this is correct or incorrect." }},
                    {{ "text": "Option D text", "explanation": "Why this is correct or incorrect." }}
                ],
                "correct_option_index": 0,  // 0-based index of the correct option
                "type": "Direct", // or "Statement", "Assertion-Reason", "Negative"
                "suggested_topic": "A short topic name (1-3 words) for this question."
            }}
        ]

        Text to generate from:
        {text_chunk}
        """

        try:
            response = self.model.generate_content(
                prompt,
                generation_config=self.generation_config
            )
            
            # Parse JSON
            mcqs_data = json.loads(response.text)
            return mcqs_data
        except Exception as e:
            print(f"Error generating MCQs: {e}")
            return []

    def save_mcqs_to_db(self, mcqs_data: List[dict], subject_id: int):
        """
        Saves generated MCQs to the database.
        Handles Topic creation/lookup automatically.
        """
        db: Session = SessionLocal()
        try:
            count = 0
            for item in mcqs_data:
                # 1. Handle Topic
                topic_name = item.get("suggested_topic", "General")
                topic = db.query(models.Topic).filter(
                    models.Topic.name == topic_name, 
                    models.Topic.subject_id == subject_id
                ).first()
                
                if not topic:
                    topic = models.Topic(name=topic_name, subject_id=subject_id)
                    db.add(topic)
                    db.commit()
                    db.refresh(topic)

                # 2. Create MCQ
                mcq = models.MCQ(
                    question_text=item["question_text"],
                    options=item["options"], # SQLAlchemy JSON type handles list/dict
                    correct_option_index=item["correct_option_index"],
                    type=item.get("type", "Direct"),
                    topic_id=topic.id
                )
                db.add(mcq)
                count += 1
            
            db.commit()
            print(f"Saved {count} MCQs to database.")
        except Exception as e:
            print(f"Database error saving MCQs: {e}")
            db.rollback()
        finally:
            db.close()

if __name__ == "__main__":
    # Test block
    test_text = """
    The Battle of Plassey was a decisive victory of the British East India Company over the Nawab of Bengal and his French allies on 23 June 1857, under the leadership of Robert Clive. 
    However, the date is actually 1757. Let's see if it catches the fact. The battle consolidated the Company's presence in Bengal, which later expanded to cover much of India.
    """
    
    # We need a subject ID to save. Let's look one up or assume 1.
    # For testing, we won't save unless we know it exists.
    generator = MCQGenerator()
    questions = generator.generate_mcqs(test_text, num_questions=2)
    print(json.dumps(questions, indent=2))
