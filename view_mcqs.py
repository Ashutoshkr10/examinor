"""
Script to view generated MCQs from the database.
"""
from database import SessionLocal
import models
import json

db = SessionLocal()

try:
    # Get all MCQs
    mcqs = db.query(models.MCQ).all()
    
    print(f"Total MCQs: {len(mcqs)}\n")
    print("=" * 80)
    
    for i, mcq in enumerate(mcqs, 1):
        print(f"\n[MCQ {i}] ID: {mcq.id}")
        print(f"Topic: {mcq.topic.name if mcq.topic else 'N/A'}")
        print(f"Type: {mcq.type}")
        print(f"\nQuestion: {mcq.question_text}")
        print(f"\nOptions:")
        
        for j, option in enumerate(mcq.options):
            marker = "✓" if j == mcq.correct_option_index else " "
            print(f"  [{marker}] {chr(65+j)}. {option['text']}")
            print(f"      Explanation: {option['explanation']}")
        
        print("\n" + "=" * 80)
    
    # Show topic summary
    print("\n\nTopic Summary:")
    topics = db.query(models.Topic).all()
    for topic in topics:
        mcq_count = db.query(models.MCQ).filter(models.MCQ.topic_id == topic.id).count()
        print(f"  - {topic.name}: {mcq_count} MCQs")

finally:
    db.close()
