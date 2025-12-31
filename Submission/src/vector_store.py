"""
Vector Store Module
Creates embeddings and stores documents in ChromaDB for semantic search
"""

import os
from typing import List, Dict
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings
from pathlib import Path


class VectorStore:
    """Manages vector embeddings and ChromaDB storage"""
    
    def __init__(self, persist_directory: str = "./chroma_db"):
        # Initialize embedding model
        print("Loading embedding model...")
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="butterbot_documents",
            metadata={"description": "Butterbot AI Research documents"}
        )
    
    def create_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Create embeddings for a list of texts"""
        embeddings = self.embedding_model.encode(texts, show_progress_bar=True)
        return embeddings.tolist()
    
    def add_documents(self, documents: List[Dict[str, str]], chunk_text: callable):
        """
        Add documents to the vector store
        documents: List of dicts with 'content', 'source', 'file_path', 'doc_type'
        chunk_text: Function to chunk text (from DocumentLoader)
        """
        print("Chunking and embedding documents...")
        
        all_chunks = []
        all_metadatas = []
        all_ids = []
        
        chunk_id = 0
        for doc in documents:
            content = doc['content']
            source = doc['source']
            doc_type = doc.get('doc_type', 'standard')
            
            # Adaptive chunking based on document type
            chunks = chunk_text(content, source=source)
            
            for i, chunk in enumerate(chunks):
                all_chunks.append(chunk)
                all_metadatas.append({
                    'source': source,
                    'chunk_index': i,
                    'total_chunks': len(chunks)
                })
                all_ids.append(f"{source}_{i}")
                chunk_id += 1
        
        print(f"Created {len(all_chunks)} chunks from {len(documents)} documents")
        
        # Create embeddings
        print("Creating embeddings...")
        embeddings = self.create_embeddings(all_chunks)
        
        # Add to ChromaDB
        print("Adding to vector store...")
        self.collection.add(
            embeddings=embeddings,
            documents=all_chunks,
            metadatas=all_metadatas,
            ids=all_ids
        )
        
        print(f"Added {len(all_chunks)} chunks to vector store")
    
    def search(self, query: str, n_results: int = 5) -> List[Dict]:
        """
        Search for similar documents
        Returns list of dicts with 'content', 'source', 'distance'
        """
        # Create query embedding
        query_embedding = self.embedding_model.encode([query])[0].tolist()
        
        # Search
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
        
        # Format results
        formatted_results = []
        if results['documents'] and len(results['documents'][0]) > 0:
            for i in range(len(results['documents'][0])):
                formatted_results.append({
                    'content': results['documents'][0][i],
                    'source': results['metadatas'][0][i]['source'],
                    'distance': results['distances'][0][i] if 'distances' in results else None
                })
        
        return formatted_results
    
    def get_collection_count(self) -> int:
        """Get the number of documents in the collection"""
        return self.collection.count()

