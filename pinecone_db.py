from pinecone import Pinecone, ServerlessSpec
from config import config

class VectorDB:
    """Pinecone Vector Database handler"""
    
    def __init__(self):
        self.api_key = config.PINECONE_API_KEY
        self.index_name = config.PINECONE_INDEX_NAME
        self.dimension = config.EMBEDDING_DIMENSION
        self.pc = None
        self.index = None
    
    def connect(self):
        """Initialize Pinecone connection and index"""
        try:
            self.pc = Pinecone(api_key=self.api_key)
            
            # Check if index exists
            existing_indexes = self.pc.list_indexes()
            index_names = [idx['name'] for idx in existing_indexes]
            
            if self.index_name not in index_names:
                print(f"Creating Pinecone index: {self.index_name}")
                self.pc.create_index(
                    name=self.index_name,
                    dimension=self.dimension,
                    metric='cosine',
                    spec=ServerlessSpec(
                        cloud='aws',
                        region='us-east-1'
                    )
                )
            
            self.index = self.pc.Index(self.index_name)
            print(f"Connected to Pinecone index: {self.index_name}")
            
        except Exception as e:
            print(f"Pinecone connection error: {e}")
            raise
    
    def upsert_vectors(self, vectors):
        """
        Upload vectors to Pinecone
        vectors: list of tuples (id, embedding, metadata)
        """
        try:
            if not self.index:
                raise Exception("Index not initialized. Call connect() first.")
            
            self.index.upsert(vectors=vectors)
            print(f"Uploaded {len(vectors)} vectors to Pinecone")
            
        except Exception as e:
            print(f"Vector upload error: {e}")
            raise
    
    def query_vectors(self, query_embedding, top_k=None):
        """
        Search for similar vectors
        Returns Pinecone query results
        """
        try:
            if not self.index:
                raise Exception("Index not initialized. Call connect() first.")
            
            if top_k is None:
                top_k = config.TOP_K_RESULTS
            
            results = self.index.query(
                vector=query_embedding,
                top_k=top_k,
                include_metadata=True
            )
            
            return results
            
        except Exception as e:
            print(f"Vector query error: {e}")
            raise
    
    def delete_vectors(self, vector_ids):
        """Delete vectors by ID"""
        try:
            if not self.index:
                raise Exception("Index not initialized. Call connect() first.")
            
            self.index.delete(ids=vector_ids)
            print(f"Deleted {len(vector_ids)} vectors from Pinecone")
            
        except Exception as e:
            print(f"Vector deletion error: {e}")
            raise