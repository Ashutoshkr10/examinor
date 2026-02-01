import os
import faiss
import numpy as np
import pickle
from typing import List, Dict, Optional
import google.generativeai as genai
import time
from dotenv import load_dotenv

load_dotenv()

class EmbeddingService:
    def __init__(self, model: str = "models/text-embedding-004"):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            print("Warning: GEMINI_API_KEY not found in environment variables.")
        genai.configure(api_key=api_key)
        self.model = model

    def get_embedding(self, text: str) -> List[float]:
        try:
            # Basic cleanup
            text = text.replace("\n", " ")
            result = genai.embed_content(
                model=self.model,
                content=text,
                task_type="retrieval_document"
            )
            return result['embedding']
        except Exception as e:
            print(f"Error generating embedding: {e}")
            return []

    def get_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        try:
            # Gemini Python SDK doesn't have a direct batch method that is as simple list-in-list-out 
            # for embed_content in the same way, or it might hit rate limits. 
            # We will loop for simplicity and robustness, or use batch_embed_contents if available.
            # Using embed_content in a loop with simple rate limiting if needed.
            
            embeddings = []
            # Using batch_embed_contents which is available in newer SDK versions
            # But let's check input size. Max batch size is usually 100 or so.
            
            batch_size = 10
            for i in range(0, len(texts), batch_size):
                batch = texts[i:i+batch_size]
                # Ensure clean input
                cleaned_batch = [t.replace("\n", " ") for t in batch]
                
                try:
                    result = genai.embed_content(
                        model=self.model,
                        content=cleaned_batch,
                        task_type="retrieval_document"
                    )
                    # Result for batch is a dict with 'embedding' key which is a list of embeddings
                    if 'embedding' in result:
                        embeddings.extend(result['embedding'])
                    else:
                        # Fallback if structure differs or single item returned odd
                        print(f"Unexpected batch result structure: {result.keys()}")
                except Exception as batch_e:
                    print(f"Batch embedding error: {batch_e}. Retrying individually.")
                    # Fallback to individual
                    for text in cleaned_batch:
                        emb = self.get_embedding(text)
                        if emb:
                            embeddings.append(emb)
                        else:
                            # Add zero vector or handle error? FAISS needs consistent dim.
                            # We'll skip or error out.
                            return []

            return embeddings
        except Exception as e:
            print(f"Error generating batch embeddings: {e}")
            return []

class VectorStore:
    def __init__(self, index_path: str = "faiss_index.bin"):
        self.index_path = index_path
        self.dimension = 768 # Default for text-embedding-004
        self.index = None
        self._load_index()

    def _load_index(self):
        if os.path.exists(self.index_path):
            try:
                self.index = faiss.read_index(self.index_path)
                print(f"Loaded FAISS index with {self.index.ntotal} vectors.")
                # Verify dimension matches
                if self.index.d != self.dimension:
                    print(f"Warning: Loaded index has dimension {self.index.d}, but model uses {self.dimension}. This will fail.")
            except Exception as e:
                print(f"Error loading index: {e}, creating new one.")
                self._create_new_index()
        else:
            self._create_new_index()

    def _create_new_index(self):
        self.index = faiss.IndexFlatL2(self.dimension)
        print(f"Created new FAISS index (dim={self.dimension}).")

    def add_vectors(self, vectors: List[List[float]]) -> List[int]:
        """
        Adds vectors to the index and returns their IDs (indices in the FAISS index).
        """
        if not vectors:
            return []
        
        vectors_np = np.array(vectors).astype('float32')
        start_id = self.index.ntotal
        self.index.add(vectors_np)
        
        # Determine the IDs assigned
        count = len(vectors)
        return list(range(start_id, start_id + count))

    def save_index(self):
        faiss.write_index(self.index, self.index_path)
        print(f"Saved FAISS index to {self.index_path}.")

    def search(self, query_vector: List[float], k: int = 5) -> tuple[List[int], List[float]]:
        """
        Returns list of indices and distances.
        """
        if self.index.ntotal == 0:
            return [], []
            
        query_np = np.array([query_vector]).astype('float32')
        distances, indices = self.index.search(query_np, k)
        return indices[0].tolist(), distances[0].tolist()

class RetrievalService:
    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStore()

    def retrieve_chunks(self, query: str, k: int = 5) -> List[int]:
        """
        Returns the embedding IDs (FAISS indices) of relevant chunks.
        """
        # For query, we use task_type="retrieval_query" implicitly via method wrapper if needed,
        # but embed_content handles it. We should be explicit if possible.
        # But EmbeddingService.get_embedding sets it to 'retrieval_document'.
        # For queries, it is often better to use 'retrieval_query'.
        # Let's simple modify get_embedding to accept task_type or handle it here.
        # For simplicity, we'll keep it as is or add a parameter.
        
        # NOTE: Gemini recommends "retrieval_query" for the question.
        try:
            # We override here effectively by direct call or modifying service
            # Let's modify service call in next iteration or just trust the model is robust.
            # Actually, let's just call the client directly here for best practice or add param to service.
            # I will assume get_embedding is generic enough for now, but strictly speaking 
            # 'retrieval_query' is better.
            
            # Re-instantiating genai config happens in Service init.
            
            result = genai.embed_content(
                model=self.embedding_service.model,
                content=query,
                task_type="retrieval_query"
            )
            query_embedding = result['embedding']
        except Exception:
             query_embedding = self.embedding_service.get_embedding(query)

        if not query_embedding:
            return []
            
        indices, _ = self.vector_store.search(query_embedding, k)
        
        valid_indices = [idx for idx in indices if idx != -1]
        return valid_indices
