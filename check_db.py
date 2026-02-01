"""
Quick script to check what subjects and chunks are in the database.
"""
from database import SessionLocal
import models

db = SessionLocal()

try:
    # Check subjects
    subjects = db.query(models.Subject).all()
    print(f"Subjects in database: {len(subjects)}")
    for s in subjects:
        print(f"  - {s.name} (ID: {s.id})")
    
    # Check chunks
    chunk_count = db.query(models.SourceChunk).count()
    print(f"\nTotal source chunks: {chunk_count}")
    
    if chunk_count > 0:
        sample_chunk = db.query(models.SourceChunk).first()
        print(f"\nSample chunk metadata:")
        print(f"  {sample_chunk.metadata_info}")
    
    # Check existing MCQs
    mcq_count = db.query(models.MCQ).count()
    print(f"\nExisting MCQs: {mcq_count}")
    
finally:
    db.close()
