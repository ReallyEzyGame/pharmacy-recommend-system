import os
import httpx


OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
MODEL_NAME = os.getenv("LLM_MODEL_NAME", "pharmacy_llama3_model")

async def generate_pharmacy_response(prompt: str, context: str, safety_warning: str = None) -> str:
    """
    Sends the user prompt along with grounded database context and safety alerts 
    to the fine-tuned LLM.
    """

    system_instruction = (
        "You are an empathetic, expert pharmacy assistant. "
        "Answer the user's question using ONLY the provided medical context. "
        "If a safety warning is present, prominently highlight it to the user. "
        "Always recommend consulting a certified healthcare professional."
    )
    
    # Construct the RAG Prompt
    full_prompt = f"""<|begin_of_text|><|start_header_id|>system<|end_header_id|>
        {system_instruction}<|eot_id|>

        <|start_header_id|>user<|end_header_id|>
        --- VERIFIED DRUG CONTEXT ---
        {context}

        --- SAFETY ALERTS ---
        {safety_warning if safety_warning else 'No immediate drug interaction risk detected.'}

        --- USER QUESTION ---
        {prompt}<|eot_id|>

        <|start_header_id|>assistant<|end_header_id|>"""

    payload = {
        "model": MODEL_NAME,
        "prompt": full_prompt,
        "stream": False,
        "options": {
            "temperature": 0.3,
            "top_p": 0.9,
            "max_tokens": 512
        }
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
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