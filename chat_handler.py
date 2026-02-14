import json
from ai_service import AIService
from pinecone_db import VectorDB
from config import config

class ChatHandler:
    def __init__(self, db_instance):
        print("Initializing TenantGuard Pipeline...")
        self.ai = AIService()
        self.vdb = VectorDB()
        self.db = db_instance  
        self.vdb.connect()
    
    # --- SESSION MANAGEMENT ---

    def get_user_sessions(self, user_id):
        """Returns list of sessions for a user."""
        sql = """
            SELECT session_id, title, created_at 
            FROM chat_sessions 
            WHERE user_id = %s 
            ORDER BY created_at DESC
        """
        return self.db.fetch_query(sql, (user_id,))

    def rename_session(self, session_id, new_title, user_id):
        """Renames a session (Security: checks user_id)"""
        sql = "UPDATE chat_sessions SET title = %s WHERE session_id = %s AND user_id = %s"
        self.db.execute_query(sql, (new_title, session_id, user_id))
        return True

    def delete_session(self, session_id, user_id):
        """Deletes a session (Security: checks user_id)"""
        # Note: ON DELETE CASCADE in MySQL handles the messages automatically
        sql = "DELETE FROM chat_sessions WHERE session_id = %s AND user_id = %s"
        self.db.execute_query(sql, (session_id, user_id))
        return True

    # --- CHAT LOGIC ---

    def format_context(self, search_results):
        context_text = ""
        sources = set()
        
        if search_results and hasattr(search_results, 'matches'):
            for match in search_results.matches:
                if match.score < 0.35: continue
                meta = match.metadata
                text_chunk = meta.get('text', '')
                source_name = meta.get('source', 'Unknown Document')
                context_text += f"\n[Source: {source_name}]\n{text_chunk}\n---\n"
                sources.add(source_name)
        return context_text, list(sources)

    def get_chat_history(self, session_id, limit=20):
        """Fetches message history for context (AI) or display (Frontend)."""
        if not session_id: return []
        sql = "SELECT role, content FROM chat_messages WHERE session_id = %s ORDER BY timestamp ASC" # ASC for display
        
        try:
            results = self.db.fetch_query(sql, (session_id,))
            return [{"role": r['role'], "content": r['content']} for r in results]
        except Exception as e:
            print(f"Error fetching history: {e}")
            return []

    def save_message(self, session_id, role, content, sources=None):
        if not session_id: return
        sql = "INSERT INTO chat_messages (session_id, role, content, cited_sources) VALUES (%s, %s, %s, %s)"
        sources_json = json.dumps(sources) if sources else None
        try:
            self.db.execute_query(sql, (session_id, role, content, sources_json))
        except Exception as e:
            print(f"Error saving message: {e}")

    def handle_chat(self, user_query, session_id):
        """
        Non-streaming chat handler (kept for backward compatibility)
        """
        # 1. Retrieval
        print(f"Searching knowledge base for session {session_id}...")
        query_vector = self.ai.get_embedding(user_query)
        if not query_vector: return "Error generating embedding.", []
            
        search_results = self.vdb.query_vectors(query_vector)
        context_text, sources = self.format_context(search_results)

        # 2. History (Get last 5 for AI context)
        full_history = self.get_chat_history(session_id)
        recent_history = full_history[-5:] if full_history else []

        # 3. Prompt
        if not context_text:
            system_prompt = "You are TenantGuard. The user asked a question, but you couldn't find specific information in your database. Politely explain that you only have access to local housing laws and suggest they consult a legal professional."
        else:
            system_prompt = f"""You are TenantGuard, an expert housing rights assistant. Your goal is to explain complex housing laws in simple, easy-to-understand language.
            
            STRICT INSTRUCTIONS:
            1. Use the Context below to answer the user's question.
            2. Structure your answer with clear headings and bullet points.
            3. BOLD specific timeframes and money amounts.
            4. Cite your sources.

            CONTEXT:
            {context_text}"""

        # 4. Generate
        print("Thinking...")
        bot_response = self.ai.generate_response(user_query, system_prompt, recent_history)
        
        if not bot_response:
            bot_response = "I apologize, but I'm having trouble connecting to my AI brain right now."

        # 5. Save
        print("Saving conversation...")
        self.save_message(session_id, 'user', user_query)
        self.save_message(session_id, 'assistant', bot_response, sources)

        return bot_response, sources

    def handle_chat_stream(self, user_query, session_id):
        """
        Streaming chat handler (Day 33 implementation)
        Yields chunks of text as they arrive from the AI
        Also yields metadata like session_id and sources
        """
        # 1. Retrieval
        print(f"Searching knowledge base for session {session_id}...")
        query_vector = self.ai.get_embedding(user_query)
        if not query_vector:
            yield {"error": "Error generating embedding."}
            return
            
        search_results = self.vdb.query_vectors(query_vector)
        context_text, sources = self.format_context(search_results)

        # 2. History (Get last 5 for AI context)
        full_history = self.get_chat_history(session_id)
        recent_history = full_history[-5:] if full_history else []

        # 3. Prompt
        if not context_text:
            system_prompt = "You are TenantGuard. The user asked a question, but you couldn't find specific information in your database. Politely explain that you only have access to local housing laws and suggest they consult a legal professional."
        else:
            system_prompt = f"""You are TenantGuard, an expert housing rights assistant. Your goal is to explain complex housing laws in simple, easy-to-understand language.
            
            STRICT INSTRUCTIONS:
            1. Use the Context below to answer the user's question.
            2. Structure your answer with clear headings and bullet points.
            3. BOLD specific timeframes and money amounts.


            CONTEXT:
            {context_text}"""

        # 4. Generate (streaming)
        print("Thinking (streaming)...")
        full_response = ""
        
        try:
            for chunk in self.ai.generate_response_stream(user_query, system_prompt, recent_history):
                if chunk is None:
                    yield {"error": "AI service error"}
                    return
                    
                if chunk:
                    full_response += chunk
                    yield {"content": chunk}
            
            # Send metadata after completion
            yield {"session_id": session_id, "sources": sources}
            
        except Exception as e:
            print(f"Streaming error: {e}")
            yield {"error": "Streaming failed"}
            return

        # 5. Save complete conversation
        print("Saving conversation...")
        self.save_message(session_id, 'user', user_query)
        self.save_message(session_id, 'assistant', full_response, sources)