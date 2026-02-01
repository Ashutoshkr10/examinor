import os
import sys
from pypdf import PdfReader
from sqlalchemy.orm import Session
from database import SessionLocal, engine
import models
import json
from rag_core import EmbeddingService, VectorStore

def ingest_pdf(file_path: str, subject_name: str, batch_size: int = 500):
    """
    Ingests a PDF file, extracts text, chunks it, generates embeddings, 
    stores text in DB and vectors in FAISS.
    """
    if not os.path.exists(file_path):
        print(f"Error: File not found at {file_path}")
        return

    # Check for API Key
    if not os.getenv("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY is not set. Cannot generate embeddings.")
        return

    print(f"Starting ingestion for {file_path}...")
    
    # 1. Read PDF
    try:
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return

    print(f"extracted {len(text)} characters.")

    # 2. Simple Cleaning (Basic)
    text = text.replace("\n\n", " ").replace("\n", " ")
    
    # 3. Chunking (approx 500 words)
    words = text.split(" ")
    chunks = []
    current_chunk = []
    
    for word in words:
        current_chunk.append(word)
        if len(current_chunk) >= batch_size:
            chunks.append(" ".join(current_chunk))
            current_chunk = []
    
    if current_chunk:
        chunks.append(" ".join(current_chunk))
        
    print(f"Created {len(chunks)} chunks.")

    # 4. Generate Embeddings & Index
    print("Generating embeddings...")
    embedding_service = EmbeddingService()
    vector_store = VectorStore()
    
    embeddings = embedding_service.get_embeddings_batch(chunks)
    if not embeddings:
        print("Failed to generate embeddings. Aborting.")
        return
        
    print(f"Generated {len(embeddings)} embeddings.")
    
    # Add to FAISS and get IDs
    faiss_ids = vector_store.add_vectors(embeddings)
    vector_store.save_index()

    # 5. Store in DB
    db: Session = SessionLocal()
    try:
        # Create Subject if not exists
        subject = db.query(models.Subject).filter(models.Subject.name == subject_name).first()
        if not subject:
            subject = models.Subject(name=subject_name)
            db.add(subject)
            db.commit()
            db.refresh(subject)
            print(f"Created new subject: {subject_name}")
        else:
            print(f"Using existing subject: {subject_name}")

        # Store chunks with their FAISS IDs
        stored_count = 0
        for i, content in enumerate(chunks):
            metadata = {
                "source": os.path.basename(file_path),
                "subject": subject_name,
                "chunk_index": i
            }
            
            # FAISS ID for this chunk
            emb_id = faiss_ids[i] if i < len(faiss_ids) else None
            
            chunk_obj = models.SourceChunk(
                content=content,
                metadata_info=metadata,
                embedding_id=emb_id
            )
            db.add(chunk_obj)
            stored_count += 1
        
        db.commit()
        print(f"Successfully stored {stored_count} chunks in database and FAISS index.")
        
    except Exception as e:
        print(f"Database error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python ingest.py <file_path> <subject_name>")
    else:
        file_path = sys.argv[1]
        subject_name = sys.argv[2]
        ingest_pdf(file_path, subject_name)
