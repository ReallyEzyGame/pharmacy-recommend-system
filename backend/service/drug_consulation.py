import os
import httpx
import json

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
MODEL_NAME = os.getenv("LLM_MODEL_NAME", "pharmacy_llama3_model")

def _build_prompt(prompt: str, context: str, safety_warning: str = None) -> str:
    """Helper function to build the LLM prompt to avoid code duplication."""
    system_instruction = (
        "You are an empathetic, expert pharmacy assistant. "
        "Answer the user's question using ONLY the provided medical context. "
        "If a safety warning is present, prominently highlight it to the user. "
        "Always recommend consulting a certified healthcare professional."
    )
    return f"""<|begin_of_text|><|start_header_id|>system<|end_header_id|>
        {system_instruction}<|eot_id|>

        <|start_header_id|>user<|end_header_id|>
        --- VERIFIED DRUG CONTEXT ---
        {context}

        --- SAFETY ALERTS ---
        {safety_warning if safety_warning else 'No immediate drug interaction risk detected.'}

        --- USER QUESTION ---
        {prompt}<|eot_id|>

        <|start_header_id|>assistant<|end_header_id|>"""

async def generate_pharmacy_response(prompt: str, context: str, safety_warning: str = None) -> str:
    full_prompt = _build_prompt(prompt, context, safety_warning)
    payload = {
        "model": MODEL_NAME,
        "prompt": full_prompt,
        "stream": False,
        "options": {"temperature": 0.3, "top_p": 0.9, "max_tokens": 512}
    }

    try:
        async with httpx.AsyncClient(timeout=45.0) as client:
            response = await client.post(OLLAMA_URL, json=payload)
            response.raise_for_status()
            data = response.json()
            return data.get("response", "I'm sorry, I couldn't process your request at this time.")
    except Exception as e:
        print(f"LLM service error: {e}")
        return (
            f"Based on our database context: {context}\n\n"
            f"Safety Note: {safety_warning if safety_warning else 'Always check with a doctor.'}\n"
            "(Note: Conversational AI assistant is currently offline)."
        )


# --- STREAMING RESPONSE (Yields data chunks for SSE) ---
async def stream_pharmacy_response(prompt: str, context: str, safety_warning: str = None):
    full_prompt = _build_prompt(prompt, context, safety_warning)
    payload = {
        "model": MODEL_NAME,
        "prompt": full_prompt,
        "stream": True,
        "options": {"temperature": 0.3, "top_p": 0.9, "max_tokens": 512}
    }

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            # client.stream MUST be used for streaming responses in httpx
            async with client.stream("POST", OLLAMA_URL, json=payload) as response:
                async for line in response.aiter_lines():
                    if line:
                        chunk = json.loads(line)
                        yield f"data: {json.dumps({'token': chunk.get('response', '')})}\n\n"
                        if chunk.get("done", False):
                            break
    except Exception as e:
        print(f"LLM streaming error: {e}")
        yield f"data: {json.dumps({'token': 'Error: Conversational AI is currently offline.'})}\n\n"