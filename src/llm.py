import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()


# CHANGED: single GeminiLLM class (google-genai SDK). The old duplicate class that still used
# ChatGroq (+ langchain messages) was removed - that is what raised "name 'ChatGroq' is not defined".
class GeminiLLM:
    
    # CHANGED: system prompt keeps the model grounded in the retrieved JNTUH context
    SYSTEM_PROMPT = (
        "You are the JNTUH Assistant. You answer student questions about JNTUH R22 B.Tech "
        "syllabus, course structure and academic regulations. "
        "Use ONLY the provided context. If the context does not contain the answer, say "
        "'I could not find this in the JNTUH documents' instead of guessing. "
        "Copy course names, course codes, credits and numbers exactly as written in the context. "
        "Be clear and concise; use bullet points for lists of subjects."
    )

    def __init__(
        self,
        model_name=None,
        api_key=None
    ):
        
        # CHANGED: default model is gemini-2.5-flash-lite (what you settled on); can be overridden
        # with GEMINI_MODEL in .env without touching code (Google is retiring/rerouting 2.5 models).
        self.model_name = model_name or os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
        
        # Use passed API key, otherwise get from .env
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        
        if not self.api_key:
            raise ValueError(
                "Gemini API key is required. "
                "Set GEMINI_API_KEY in your .env file."
            )
        
        # Create Gemini client
        self.client = genai.Client(
            api_key=self.api_key
        )

        # CHANGED: generation settings (same temperature as your old Groq config)
        self.config = types.GenerateContentConfig(
            system_instruction=self.SYSTEM_PROMPT,
            temperature=0.1,
        )
        
        print(f"Initialized Gemini LLM with model: {self.model_name}")
    
    
    def generate_response(
        self,
        query: str,
        context: str,
        max_length: int = 500
    ) -> str:
        
        # CHANGED: prompt = retrieved context + question; max_length is now actually used
        prompt = f"""Context:
{context}

Question: {query}

Answer the question using only the context above, in under {max_length} words.
If the context does not contain enough information, say so.

Answer:"""
        
        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=self.config   # CHANGED: pass system prompt + temperature
            )
            
            # CHANGED: response.text can be None (e.g. blocked/empty response)
            return response.text or "The model returned an empty response."
        
        except Exception as e:
            return f"Error generating response: {str(e)}"
    
    
    def generate_response_simple(
        self,
        query: str,
        context: str
    ) -> str:
        
        prompt = f"""
Based on the following context, answer the question.

Context:
{context}

Question:
{query}

Answer:
"""
        
        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )
            
            return response.text
        
        except Exception as e:
            return f"Error: {str(e)}"
