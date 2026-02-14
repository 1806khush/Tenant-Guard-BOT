import requests
import json
import time
from config import config

class AIService:
    def __init__(self):
        self.api_key = config.OPENAI_API_KEY
        self.base_url = config.OPENAI_BASE_URL
        
        # Load models from Config
        self.chat_model = config.OPENAI_MODEL
        self.embedding_model = config.OPENAI_EMBEDDING_MODEL
        
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "HTTP-Referer": "http://localhost:5000", 
            "X-Title": "TenantGuard Bot",            
            "Content-Type": "application/json"
        }

    def get_embedding(self, text):
        """
        Converts text into a vector using the configured embedding model.
        """
        endpoint = f"{self.base_url}/embeddings"
        clean_text = text.replace("\n", " ")

        payload = {
            "model": self.embedding_model,  
            "input": clean_text
        }

        try:
            response = requests.post(
                endpoint, 
                headers=self.headers, 
                json=payload,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            embedding = data['data'][0]['embedding']
            return embedding

        except requests.exceptions.RequestException as e:
            print(f"Embedding API Error: {e}")
            if 'response' in locals() and response.text:
                print(f"   Details: {response.text}")
            return None

    def generate_response(self, user_message, system_prompt, chat_history=None):
        """
        Non-streaming response generation (kept for backward compatibility)
        """
        endpoint = f"{self.base_url}/chat/completions"
        
        messages = [{"role": "system", "content": system_prompt}]
        if chat_history:
            messages.extend(chat_history)
        messages.append({"role": "user", "content": user_message})

        payload = {
            "model": self.chat_model,  
            "messages": messages,
            "temperature": 0.3,
            "max_tokens": 500
        }

        try:
            response = requests.post(endpoint, headers=self.headers, json=payload, timeout=30)
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content']
            elif response.status_code == 402:
                print("Insufficient Credits.")
                return None
            else:
                print(f"API Error: {response.status_code} - {response.text}")
                return None

        except Exception as e:
            print(f"General AI Error: {e}")
            return None

    def generate_response_stream(self, user_message, system_prompt, chat_history=None):
        """
        Yields text chunks as they arrive from the API
        """
        endpoint = f"{self.base_url}/chat/completions"
        
        messages = [{"role": "system", "content": system_prompt}]
        if chat_history:
            messages.extend(chat_history)
        messages.append({"role": "user", "content": user_message})

        payload = {
            "model": self.chat_model,  
            "messages": messages,
            "temperature": 0.3,
            "max_tokens": 500,
            "stream": True  # Enable streaming
        }

        try:
            response = requests.post(
                endpoint, 
                headers=self.headers, 
                json=payload, 
                timeout=60,
                stream=True  # Important: Enable streaming in requests
            )
            
            if response.status_code != 200:
                print(f"API Error: {response.status_code}")
                yield None
                return
            
            # Process the stream
            for line in response.iter_lines():
                if line:
                    line = line.decode('utf-8')
                    
                    # SSE format: "data: {...}"
                    if line.startswith('data: '):
                        data_str = line[6:]  # Remove "data: " prefix
                        
                        # Check for end of stream
                        if data_str == '[DONE]':
                            break
                        
                        try:
                            data = json.loads(data_str)
                            
                            # Extract content delta from the response
                            if 'choices' in data and len(data['choices']) > 0:
                                delta = data['choices'][0].get('delta', {})
                                content = delta.get('content', '')
                                
                                if content:
                                    yield content
                                    
                        except json.JSONDecodeError as e:
                            print(f"JSON decode error: {e}")
                            continue
                            
        except requests.exceptions.RequestException as e:
            print(f"Streaming API Error: {e}")
            yield None
        except Exception as e:
            print(f"General Streaming Error: {e}")
            yield None