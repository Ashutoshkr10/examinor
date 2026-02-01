import sys
import os

# Add parent dir to path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag_core import RetrievalService, EmbeddingService

def test_rag():
    print("Checking RAG components...")
    
    if not os.getenv("GEMINI_API_KEY"):
        print("WARNING: GEMINI_API_KEY not set. Skipping live embedding test.")
        return

    # 1. Test Embedding
    print("\n1. Testing Embedding Service...")
    emb_service = EmbeddingService()
    try:
        vec = emb_service.get_embedding("Test query")
        print(f"Success! Generated embedding of length {len(vec)}")
    except Exception as e:
        print(f"Embedding failed: {e}")
        return

    # 2. Test Retrieval (requires data to be ingested first)
    print("\n2. Testing Retrieval...")
    if not os.path.exists("faiss_index.bin"):
        print("Note: faiss_index.bin not found. Run ingest.py first to populate the index.")
    else:
        retriever = RetrievalService()
        indices = retriever.retrieve_chunks("test query", k=3)
        print(f"Retrieved chunk indices: {indices}")

if __name__ == "__main__":
    test_rag()
