import httpx
import os

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://ollama:11434/api/generate")
LLM_MODEL_NAME = os.getenv("LLM_MODEL_NAME", "pharmacy_llama3_model")

async def extract_search_keywords(user_query: str) -> str:
    """Strips conversational fluff and extracts core medical keywords."""
    prompt = f"""<|begin_of_text|><|start_header_id|>system<|end_header_id|> You are a medical search query generator. Extract ONLY the drug names, active ingredients, or medical conditions from the user's text.  Return ONLY the keywords separated by spaces. Do NOT answer the question. Do NOT include conversational words like "What is" or "Tell me". <|eot_id|><|start_header_id|>user<|end_header_id|> {user_query}<|eot_id|><|start_header_id|>assistant<|end_header_id|>"""

    payload = {
        "model": LLM_MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.3,
            "max_tokens": 15
        }
    }

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.post(OLLAMA_URL, json=payload)
            data = response.json()

            return data.get("response", user_query).strip()
    except Exception:
        print(f"Warning: extracte process timeout, use user query without extracting")
        return user_query