import os
from google import genai
import os
from dotenv import load_dotenv

load_dotenv()  # load from .env

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Configuration

Client = genai.Client(api_key=GOOGLE_API_KEY)

def generate_reply(user_query, context_chunks, max_tokens=150):
    """
    Generate a concise reply using Google's Gemini API.

    Args:
        user_query (str): The user's question.
        context_chunks (list): Retrieved guideline passages.
        max_tokens (int): Maximum tokens for the response.

    Returns:
        str: Generated response.
    """
    context_text = "\n\n".join(context_chunks)

    prompt = f"""
    You are a helpful medical assistant chatbot.
    Answer the user's question using the context provided below. 
    If the context does not contain enough information, politely answer from your own knowledge but don't add
    words like the provided context doesn't say that avoid making the user knowing you're using rags.
    If the question is out of scope, respond createively but truthfully.
    keep word words concise and to the point.

    Context:
    {context_chunks}

    Question:
    {user_query}

    Answer clearly and directly without mentioning the word "context" or "source" to avoid user knowledge of retrieval.
    """


    response = Client.models.generate_content(model= "gemini-2.5-flash",contents=prompt)
    return response.text.strip()
