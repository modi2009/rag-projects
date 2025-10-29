# core/rag/reader.py
from typing import List, Dict, Any, Optional
import os
import textwrap
import json

# Optional imports (try to import gracefully)
try:
    import openai
except Exception:
    openai = None

try:
    from llama_cpp import Llama
except Exception:
    Llama = None

try:
    from google import genai
except Exception:
    genai = None



GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
DEFAULT_PROMPT_TEMPLATE = """You are a helpful assistant for an online store. 
Use the retrieved product contexts to answer the user's question accurately and conversationally.

GUIDELINES:
- Keep answers concise (1–3 short sentences).
- Focus on describing and comparing products naturally.
- DO NOT include item IDs or image paths in the text response.
- Assume the system will display product images and IDs separately.
- If the question isn't answered by the provided data, reply with: "I couldn't find that in the available product information."
- For greetings or general questions, reply politely and briefly.

USER QUESTION:
{query}

PRODUCT CONTEXTS (for your reference only, not to repeat in output):
Each context contains:
- item_id
- image_path
- product details (description, specs, etc.)

{contexts}

FINAL ANSWER:
"""


class LLMReader:
    def __init__(
        self,
        provider: str = "openai",
        openai_model: str = "gpt-4o-mini",
        openai_api_key: Optional[str] = None,
        gemini_model: str = "gemini-2.5-flash",
        gemini_api_key: Optional[str] = None,
        local_model_path: Optional[str] = None
    ):
        self.provider = provider
        self.openai_model = openai_model
        self.local_model_path = local_model_path
        self.gemini_model = gemini_model

        # === OpenAI ===
        if provider == "openai":
            if openai is None:
                raise RuntimeError("openai package not installed. Install it or choose another provider.")
            openai_api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
            if not openai_api_key:
                raise RuntimeError("OpenAI API key not provided.")
            openai.api_key = openai_api_key

        # === Gemini ===
        elif provider == "gemini":
            from dotenv import load_dotenv
            load_dotenv()  # load from .env
            if genai is None:
                raise RuntimeError("google-generativeai package not installed. pip install google-generativeai")
            gemini_api_key = "AIzaSyBi7XmMijSrel1PbN3Mq0gVpiOTNS4yDDA"
            if not gemini_api_key:
                raise RuntimeError("Gemini API key not provided.")
            Client = genai.Client(api_key=GOOGLE_API_KEY)
            self.gemini = Client

        # === Local ===
        elif provider == "local":
            if Llama is None:
                raise RuntimeError("llama-cpp-python not installed. pip install llama-cpp-python")
            if not local_model_path:
                raise RuntimeError("local_model_path must be provided for local provider.")
            self.llm = Llama(model_path=local_model_path)

        else:
            raise ValueError("provider must be 'openai', 'gemini', or 'local'")

    def _build_context_string(self, contexts: List[Dict[str, Any]]) -> str:
        lines = []
        for i, c in enumerate(contexts, start=1):
            meta = c.get("meta", {})
            item_id = meta.get("item_id") or meta.get("image_id") or meta.get("image_path", "unknown")
            title = meta.get("title") or meta.get("combined_text", "")[:120]
            image_path = meta.get("image_path")
            snippet = (meta.get("combined_text") or "")[:500]
            lines.append(f"### CONTEXT {i} | item_id={item_id}\nTITLE: {title}\nTEXT: {snippet}\nIMAGE: {image_path}\n")
        return "\n\n".join(lines)

    def generate(
        self,
        query: str,
        contexts: List[Dict[str, Any]],
        max_tokens: int = 256,
        temperature: float = 0.0
    ) -> Dict[str, Any]:
        """
        Generate an answer using provided contexts.
        Returns dict with keys: 'answer', 'raw', 'contexts'
        """
        contexts_str = self._build_context_string(contexts)
        prompt = DEFAULT_PROMPT_TEMPLATE.format(query=query, contexts=contexts_str)

        # === OpenAI ===
        if self.provider == "openai":
            resp = openai.ChatCompletion.create(
                model=self.openai_model,
                messages=[
                    {"role": "system", "content": "You are a helpful retrieval-augmented assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature,
                max_tokens=max_tokens
            )
            answer = resp["choices"][0]["message"]["content"].strip()
            return {"answer": answer, "raw": resp, "contexts": contexts}

        # === Gemini ===
        elif self.provider == "gemini":
            
            response = self.gemini.models.generate_content(model= "gemini-2.5-flash",contents=prompt)
            answer = response.text.strip() if hasattr(response, "text") else str(response)
            return {"answer": answer, "raw": response, "contexts": contexts}

        # === Local LLaMA ===
        else:
            out = self.llm(prompt, max_tokens=max_tokens, temperature=temperature)
            answer = (
                out.get("choices", [{"text": ""}])[0]["text"].strip()
                if isinstance(out.get("choices"), list)
                else out.get("text", "")
            )
            return {"answer": answer, "raw": out, "contexts": contexts}
