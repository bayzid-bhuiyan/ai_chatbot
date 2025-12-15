import os
import json
from groq import Groq

# REPLACE WITH YOUR ACTUAL GROQ API KEY
GROQ_API_KEY = "ENTER_KEY" 

client = Groq(api_key=GROQ_API_KEY)

def ask_groq_rag(user_query, context=None):
    """
    1. RAG Mode (Context Provided): Uses context to answer.
    2. Learning Mode (No Context): Generates JSON for DB.
    """
    
    if context:
        # --- RAG MODE ---
        # The AI sees the DB data and answers the user
        system_prompt = f"""
        You are a helpful AI assistant.
        Use the following context to answer the user's question.
        If the answer is not in the context, just say "I don't have that information in my documents."
        
        CONTEXT:
        {context}
        """
        # Simple text response for RAG
        response_format = None 
    else:
        # --- LEARNING MODE ---
        # The AI answers generally AND structures data for your DB
        system_prompt = """
        You are a helpful AI.
        1. Answer the question clearly.
        2. You MUST respond with valid JSON ONLY.
        
        JSON Schema:
        {
            "answer": "Natural language answer",
            "db_entry": {
                "category": "general",
                "title": "Short Topic Title",
                "content": "Summary of facts to save",
                "price": null
            }
        }
        """
        # Enforce JSON mode (Llama3 feature)
        response_format = {"type": "json_object"}

    try:
        completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_query}
            ],
            # UPDATE: Use the supported model name
            model="llama-3.3-70b-versatile", 
            response_format=response_format,
        )

        content = completion.choices[0].message.content

        if context:
            # Return simple text for RAG
            return {
                "answer": content,
                "source": "database (RAG)",
                "db_entry": None
            }
        else:
            # Parse JSON for Learning Mode
            data = json.loads(content)
            return {
                "answer": data.get("answer"),
                "source": "groq (learned)",
                "db_entry": data.get("db_entry")
            }

    except Exception as e:
        print(f"Groq API Error: {e}")
        return {
            "answer": "I'm having trouble connecting to my brain.",
            "source": "error",
            "db_entry": None
        }