import os
import uuid
import PyPDF2
from ai_service import AIService
from pinecone_db import VectorDB
from config import config

class DocumentProcessor:
    def __init__(self):
        self.ai = AIService()
        self.vdb = VectorDB()
        self.vdb.connect()

    def extract_text_from_pdf(self, file_path):
        """Reads a PDF file and returns the full text."""
        text = ""
        try:
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            print(f"Error extracting text: {e}")
            return None
        return text

    def chunk_text(self, text, chunk_size=500, overlap=50):
        """Splits text into overlapping chunks."""
        chunks = []
        start = 0
        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start += chunk_size - overlap
        return chunks

    def process_document(self, file_path, filename, user_id, upload_id):
        """
        Main pipeline: PDF -> Text -> Chunks -> Embeddings -> Pinecone
        """
        print(f"Processing {filename} for user {user_id}...")
        
        # 1. Extract
        raw_text = self.extract_text_from_pdf(file_path)
        if not raw_text:
            return False, "Failed to extract text"

        # 2. Chunk
        text_chunks = self.chunk_text(raw_text)
        print(f"Split into {len(text_chunks)} chunks.")

        # 3. Embed & Prepare Vectors
        vectors_to_upsert = []
        
        for i, chunk in enumerate(text_chunks):
            embedding = self.ai.get_embedding(chunk)
            if not embedding:
                continue
                
            chunk_id = f"{upload_id}_{i}"
            
            metadata = {
                "text": chunk,
                "source": filename,
                "user_id": str(user_id), # crucial for privacy
                "upload_id": upload_id,
                "chunk_index": i
            }
            
            vectors_to_upsert.append((chunk_id, embedding, metadata))

        # 4. Upsert to Pinecone
        if vectors_to_upsert:
            success = self.vdb.upsert_vectors(vectors_to_upsert)
            return success, len(vectors_to_upsert)
        
        return False, "No vectors generated"