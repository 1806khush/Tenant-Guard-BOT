import os
import uuid
import time
from pypdf import PdfReader
from ai_service import AIService
from pinecone_db import VectorDB
from mysql_db import Database
from config import config

class DocumentProcessor:
    def __init__(self):
        print("Initializing Document Processor...")
        self.ai = AIService()
        self.vdb = VectorDB()
        self.db = Database()
        
        # Connect to databases
        self.vdb.connect()
        
        try:
            conn = self.db.connect()
            if not conn:
                raise Exception("MySQL Connection failed (returned None)")
        except Exception as e:
            print(f"MySQL Error: {e}")
            raise e

    def extract_text_from_pdf(self, pdf_path):
        """Opens PDF and returns the full text string."""
        print(f"Reading: {pdf_path}")
        text = ""
        try:
            reader = PdfReader(pdf_path)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
            text = text.replace('\u0000', '') # Remove null bytes
            print(f"Extracted {len(text)} characters.")
            return text
        except Exception as e:
            print(f"Error reading PDF: {e}")
            return None

    def chunk_text(self, text, chunk_size, overlap):
        """Splits text into overlapping chunks."""
        chunks = []
        start = 0
        text_len = len(text)

        while start < text_len:
            end = start + chunk_size
            chunk = text[start:end]
            
            # Simple cleanup: remove excessive newlines in the chunk
            clean_chunk = " ".join(chunk.split())
            
            if len(clean_chunk) > 50:
                chunks.append(clean_chunk)
            
            start += (chunk_size - overlap)
            
        print(f"Split into {len(chunks)} chunks.")
        return chunks

    def process_document(self, file_path, doc_type="handbook"):
        """Main workflow: Read -> Chunk -> Embed -> Save to DBs"""
        
        # 1. Extract
        full_text = self.extract_text_from_pdf(file_path)
        if not full_text: return

        # 2. Chunk
        chunks = self.chunk_text(full_text, config.CHUNK_SIZE, config.CHUNK_OVERLAP)

        # 3. Generate Metadata for MySQL
        filename = os.path.basename(file_path)
        doc_id = str(uuid.uuid4())
        
        print("Saving metadata to MySQL...")
        sql = """
            INSERT INTO document_metadata (doc_id, filename, doc_type, chunk_count) 
            VALUES (%s, %s, %s, %s)
        """
        self.db.execute_query(sql, (doc_id, filename, doc_type, len(chunks)))

        # 4. Embed & Upload to Pinecone
        print("Generating embeddings and uploading to Pinecone...")
        vectors_to_upload = []
        
        for i, chunk_text in enumerate(chunks):
            # Get Embedding
            embedding = self.ai.get_embedding(chunk_text)
            
            if embedding:
                # Pinecone ID: docID_chunkIndex
                vector_id = f"{doc_id}_{i}"
                
                # Metadata for retrieval
                metadata = {
                    "text": chunk_text,
                    "source": filename,
                    "doc_id": doc_id,
                    "type": doc_type
                }
                
                vectors_to_upload.append((vector_id, embedding, metadata))
                print(f"   Processing chunk {i+1}/{len(chunks)}...", end="\r")

        # Upload in batches
        if self.vdb.upsert_vectors(vectors_to_upload):
            print(f"\n  Success! Document '{filename}' processed.")
        else:
            print(f"\n  Failed to upload vectors for '{filename}'.")

if __name__ == "__main__":
    processor = DocumentProcessor()
    TEST_PDF = "documents/handbooks/tenants_rights.pdf"
    
    if os.path.exists(TEST_PDF):
        processor.process_document(TEST_PDF)
    else:
        print(f"File not found: {TEST_PDF}")
        print("Please download a PDF and place it in 'documents/handbooks/'")