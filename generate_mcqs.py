"""
Script to generate MCQs from ingested source chunks.
This retrieves chunks from the database and generates MCQs using the MCQGenerator.
"""
import os
import sys
from dotenv import load_dotenv
from sqlalchemy.orm import Session
from database import SessionLocal
import models
from mcq_generator import MCQGenerator

load_dotenv()

def generate_mcqs_from_chunks(subject_name: str, num_chunks: int = 10, questions_per_chunk: int = 3):
    """
    Generate MCQs from source chunks for a given subject.
    
    Args:
        subject_name: Name of the subject to generate MCQs for
        num_chunks: Number of chunks to process
        questions_per_chunk: Number of questions to generate per chunk
    """
    db: Session = SessionLocal()
    
    try:
        # 1. Find the subject
        subject = db.query(models.Subject).filter(models.Subject.name == subject_name).first()
        if not subject:
            print(f"Error: Subject '{subject_name}' not found in database.")
            print("Available subjects:")
            subjects = db.query(models.Subject).all()
            for s in subjects:
                print(f"  - {s.name}")
            return
        
        print(f"Found subject: {subject.name} (ID: {subject.id})")
        
        # 2. Get source chunks
        chunks = db.query(models.SourceChunk).limit(num_chunks).all()
        
        if not chunks:
            print("Error: No source chunks found. Please run ingestion first.")
            return
        
        print(f"Found {len(chunks)} chunks to process.")
        
        # 3. Initialize MCQ Generator
        print("Initializing MCQ Generator...")
        generator = MCQGenerator()
        
        # 4. Generate MCQs for each chunk
        total_generated = 0
        for i, chunk in enumerate(chunks, 1):
            print(f"\n[{i}/{len(chunks)}] Processing chunk {chunk.id}...")
            print(f"Content preview: {chunk.content[:100]}...")
            
            # Generate MCQs
            mcqs_data = generator.generate_mcqs(chunk.content, num_questions=questions_per_chunk)
            
            if mcqs_data:
                print(f"  Generated {len(mcqs_data)} MCQs")
                
                # Save to database
                generator.save_mcqs_to_db(mcqs_data, subject.id)
                total_generated += len(mcqs_data)
            else:
                print("  Failed to generate MCQs for this chunk")
        
        print(f"\n✅ Successfully generated {total_generated} MCQs!")
        
        # 5. Show summary
        total_mcqs = db.query(models.MCQ).count()
        print(f"\nDatabase Summary:")
        print(f"  Total MCQs: {total_mcqs}")
        
        topics = db.query(models.Topic).filter(models.Topic.subject_id == subject.id).all()
        print(f"  Topics created: {len(topics)}")
        for topic in topics:
            mcq_count = db.query(models.MCQ).filter(models.MCQ.topic_id == topic.id).count()
            print(f"    - {topic.name}: {mcq_count} MCQs")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    # Parse command line arguments
    if len(sys.argv) < 2:
        print("Usage: python generate_mcqs.py <subject_name> [num_chunks] [questions_per_chunk]")
        print("\nExample:")
        print("  python generate_mcqs.py \"Modern History\" 10 3")
        print("\nThis will generate 3 questions from each of 10 chunks (30 total MCQs)")
        sys.exit(1)
    
    subject_name = sys.argv[1]
    num_chunks = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    questions_per_chunk = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    
    print(f"Starting MCQ generation...")
    print(f"Subject: {subject_name}")
    print(f"Chunks to process: {num_chunks}")
    print(f"Questions per chunk: {questions_per_chunk}")
    print(f"Expected total: {num_chunks * questions_per_chunk} MCQs\n")
    
    generate_mcqs_from_chunks(subject_name, num_chunks, questions_per_chunk)
