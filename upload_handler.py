import os
import uuid
from werkzeug.utils import secure_filename
import PyPDF2
from ai_service import AIService
from pinecone_db import VectorDB
from config import config

class UploadHandler:
    """Handle document uploads with full processing pipeline"""
    
    def __init__(self, db_instance):
        self.db = db_instance
        self.ai_service = AIService()
        self.vector_db = VectorDB()
        self.allowed_extensions = {'pdf'}
        self.max_file_size = 10 * 1024 * 1024  # 10MB
        
        # Ensure vector DB is connected
        try:
            self.vector_db.connect()
        except Exception as e:
            print(f"âš  Warning: Pinecone connection failed: {e}")
    
    def allowed_file(self, filename):
        """Check if file extension is allowed"""
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in self.allowed_extensions
    
    def extract_text_from_pdf(self, file_stream):
        """Extract text from PDF file"""
        try:
            pdf_reader = PyPDF2.PdfReader(file_stream)
            text = ""
            
            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                except Exception as e:
                    print(f"âš  Warning: Could not extract page {page_num}: {e}")
            
            # Clean text
            text = text.replace('\x00', '')  # Remove null bytes
            text = ' '.join(text.split())    # Normalize whitespace
            
            return text
            
        except Exception as e:
            print(f"âŒ PDF extraction error: {e}")
            return None
    
    def chunk_text(self, text, chunk_size=None, overlap=None):
        """Split text into overlapping chunks"""
        if chunk_size is None:
            chunk_size = config.CHUNK_SIZE
        if overlap is None:
            overlap = config.CHUNK_OVERLAP
        
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), chunk_size - overlap):
            chunk = ' '.join(words[i:i + chunk_size])
            if chunk:
                chunks.append(chunk)
        
        return chunks
    
    def process_document(self, file, filename, upload_id, user_id):
        """
        Process uploaded document:
        1. Extract text from PDF
        2. Chunk the text
        3. Generate embeddings
        4. Upload to Pinecone
        5. Update database
        """
        try:
            # Update status to processing
            self.db.execute_query(
                "UPDATE uploaded_documents SET processing_status = 'processing' WHERE upload_id = %s",
                (upload_id,)
            )
            
            print(f"\nðŸ“„ Processing document: {filename}")
            
            # Step 1: Extract text
            print("   1/4 Extracting text from PDF...")
            file.seek(0)  # Reset file pointer
            text = self.extract_text_from_pdf(file)
            
            if not text or len(text.strip()) < 50:
                raise Exception("Could not extract enough text from PDF (file may be scanned/image-based)")
            
            print(f"   âœ“ Extracted {len(text)} characters")
            
            # Step 2: Chunk text
            print("   2/4 Creating text chunks...")
            chunks = self.chunk_text(text)
            
            if not chunks:
                raise Exception("No text chunks created")
            
            print(f"   âœ“ Created {len(chunks)} chunks")
            
            # Step 3: Generate embeddings and prepare vectors
            print("   3/4 Generating embeddings...")
            vectors = []
            doc_id = str(uuid.uuid4())
            
            for idx, chunk in enumerate(chunks):
                # Generate embedding
                embedding = self.ai_service.get_embedding(chunk)
                
                if not embedding:
                    print(f"   âš  Warning: Failed to generate embedding for chunk {idx}")
                    continue
                
                # Create vector with metadata
                vector_id = f"{doc_id}_chunk_{idx}"
                metadata = {
                    'text': chunk[:1000],  # Store first 1000 chars
                    'doc_id': doc_id,
                    'upload_id': upload_id,
                    'user_id': str(user_id),
                    'filename': filename,
                    'chunk_index': idx,
                    'source': filename,
                    'doc_type': 'user_upload'
                }
                
                vectors.append((vector_id, embedding, metadata))
                
                # Progress indicator
                if (idx + 1) % 10 == 0:
                    print(f"   âœ“ Processed {idx + 1}/{len(chunks)} chunks")
            
            if not vectors:
                raise Exception("No embeddings generated")
            
            print(f"   âœ“ Generated {len(vectors)} embeddings")
            
            # Step 4: Upload to Pinecone
            print("   4/4 Uploading to vector database...")
            self.vector_db.upsert_vectors(vectors)
            print(f"   âœ“ Uploaded to Pinecone")
            
            # Step 5: Save metadata to database
            metadata_sql = """
                INSERT INTO document_metadata 
                (doc_id, user_id, filename, doc_type, chunk_count)
                VALUES (%s, %s, %s, 'user_upload', %s)
            """
            self.db.execute_query(metadata_sql, (doc_id, user_id, filename, len(chunks)))
            
            # Update upload status to completed
            update_sql = """
                UPDATE uploaded_documents 
                SET processing_status = 'completed', pinecone_doc_id = %s
                WHERE upload_id = %s
            """
            self.db.execute_query(update_sql, (doc_id, upload_id))
            
            print(f"âœ… Document processed successfully: {filename}")
            return True
            
        except Exception as e:
            print(f"âŒ Error processing document: {e}")
            
            # Update status to failed
            self.db.execute_query(
                "UPDATE uploaded_documents SET processing_status = 'failed' WHERE upload_id = %s",
                (upload_id,)
            )
            
            return False
    
    def handle_upload(self, file, user_id):
        """
        Process file upload
        Returns: (response_dict, status_code)
        """
        if not file or file.filename == '':
            return {"error": "No file selected"}, 400
        
        if not self.allowed_file(file.filename):
            return {"error": "Only PDF files are supported"}, 400
        
        # Check file size
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)
        
        if file_size > self.max_file_size:
            return {"error": "File size exceeds 10MB limit"}, 400
        
        # Generate unique upload ID
        upload_id = str(uuid.uuid4())
        filename = secure_filename(file.filename)
        
        try:
            # Save to database
            sql = """
                INSERT INTO uploaded_documents 
                (upload_id, user_id, filename, file_size, processing_status)
                VALUES (%s, %s, %s, %s, 'pending')
            """
            self.db.execute_query(sql, (upload_id, user_id, filename, file_size))
            
            # Process the document (extract, chunk, embed, upload)
            success = self.process_document(file, filename, upload_id, user_id)
            
            if success:
                return {
                    "message": "File uploaded and processed successfully",
                    "upload_id": upload_id,
                    "filename": filename
                }, 200
            else:
                return {
                    "error": "File uploaded but processing failed. Check if PDF contains readable text.",
                    "upload_id": upload_id
                }, 500
            
        except Exception as e:
            print(f"Upload error: {e}")
            return {"error": f"Upload failed: {str(e)}"}, 500
    
    def get_user_documents(self, user_id):
        """Get all documents for a user"""
        sql = """
            SELECT upload_id, filename, file_size, upload_date, processing_status
            FROM uploaded_documents
            WHERE user_id = %s
            ORDER BY upload_date DESC
        """
        try:
            return self.db.fetch_query(sql, (user_id,))
        except Exception as e:
            print(f"Get documents error: {e}")
            return []
    
    def delete_document(self, upload_id, user_id):
        """
        Delete a document (security: checks user_id)
        Also deletes vectors from Pinecone
        Returns: (response_dict, status_code)
        """
        try:
            # Check ownership and get doc_id
            check_sql = """
                SELECT user_id, pinecone_doc_id 
                FROM uploaded_documents 
                WHERE upload_id = %s
            """
            result = self.db.fetch_query(check_sql, (upload_id,))
            
            if not result:
                return {"error": "Document not found"}, 404
            
            if result[0]['user_id'] != user_id:
                return {"error": "Unauthorized"}, 403
            
            doc_id = result[0]['pinecone_doc_id']
            
            # Delete vectors from Pinecone if they exist
            if doc_id:
                try:
                    # Get all vector IDs for this document
                    metadata_sql = "SELECT chunk_count FROM document_metadata WHERE doc_id = %s"
                    meta_result = self.db.fetch_query(metadata_sql, (doc_id,))
                    
                    if meta_result:
                        chunk_count = meta_result[0]['chunk_count']
                        vector_ids = [f"{doc_id}_chunk_{i}" for i in range(chunk_count)]
                        
                        # Delete from Pinecone
                        self.vector_db.delete_vectors(vector_ids)
                        print(f"âœ“ Deleted {len(vector_ids)} vectors from Pinecone")
                    
                    # Delete from document_metadata
                    self.db.execute_query("DELETE FROM document_metadata WHERE doc_id = %s", (doc_id,))
                    
                except Exception as e:
                    print(f"âš  Warning: Could not delete vectors: {e}")
            
            # Delete from uploaded_documents
            delete_sql = "DELETE FROM uploaded_documents WHERE upload_id = %s"
            self.db.execute_query(delete_sql, (upload_id,))
            
            return {"message": "Document deleted successfully"}, 200
            
        except Exception as e:
            print(f"Delete document error: {e}")
            return {"error": "Deletion failed"}, 500