from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from schemas.drug_search import RecommendRequest
from service.auth import get_current_user
from service.drug_consulation import generate_pharmacy_response, stream_pharmacy_response
from service.drug_search import query_recommendations
router = APIRouter(prefix="/api")


class ChatRequest(BaseModel):
    message: str
    current_medications: Optional[List[str]] = []

class ChatResponse(BaseModel):
    status: str
    reply: str
    retrieved_context: List[str]
    safety_warning: Optional[str] = None

@router.post("/chat", response_model=ChatResponse)
async def chat_pharmacy_assistant(
    request: ChatRequest,
    background_tasks: BackgroundTasks,
    user_id: str = Depends(get_current_user)
):
    user_msg = request.message.strip()
    if not user_msg:
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    recommend_payload = RecommendRequest(
        query=user_msg,
        current_medications=request.current_medications,
        top_k=3
    )

    search_response = await query_recommendations(recommend_payload, background_tasks, user_id)
    retrieved_drugs: List[Dict[str, Any]] = search_response.get("recommendation", [])

    context_blocks = []
    warnings_found = []

    for drug in retrieved_drugs:
        drug_block = (
            f"Drug Name: {drug.get('med_name', 'N/A')}\n"
            f"Disease/Indication: {drug.get('disease_name', 'N/A')}\n"
            f"Ingredients: {', '.join(drug.get('clean_ingredients', []))}\n"
            f"Content: {drug.get('drug_content', 'N/A')}"
        )
        context_blocks.append(drug_block)
        if "interaction_warning" in drug:
            warnings_found.append(f"{drug.get('med_name')}: {drug['interaction_warning']}")

    formatted_context = "\n--\n".join(context_blocks) if context_blocks else "No specific drug records found."
    combined_warning = " | ".join(warnings_found) if warnings_found else None

    ai_reply = await generate_pharmacy_response(
        prompt=user_msg,
        context=formatted_context,
        safety_warning=combined_warning
    )
    print(f"Context: {formatted_context}\n")
    print(f"Chat response: {ai_reply}")
    
    return ChatResponse(
        status="success",
        reply=ai_reply,
        retrieved_context=context_blocks,
        safety_warning=combined_warning   # EACH DRUG, NOT ALL, and check for warning if it's exists or not
    )


@router.post("/chat/stream")
async def stream_chat(request: ChatRequest, background_tasks: BackgroundTasks, user_id: str = Depends(get_current_user)):
    payload = RecommendRequest(
        query=request.message,
        current_medications=request.current_medications,
        top_k=5
    )
    search_res = await query_recommendations(payload, background_tasks, user_id)
    retrieved_drugs = search_res.get("recommendation", [])

    context_blocks = []
    warnings_found = []

    for drug in retrieved_drugs:
        drug_block = (
            f"Drug Name: {drug.get('med_name', 'N/A')}\n"
            f"Disease/Indication: {drug.get('disease_name', 'N/A')}\n"
            f"Ingredients: {', '.join(drug.get('clean_ingredients', []))}\n"
            f"Content: {drug.get('drug_content', 'N/A')}"
        )

        context_blocks.append(drug_block)
        if "iteraction_warning" in drug:
            warnings_found.append(f"{drug.get('med_name')}: {drug['interaction_warning']}")

    formatted_context = "\n--\n".join(context_blocks) if context_blocks else "No specific drug records found."
    combined_warning = " | ".join(warnings_found) if warnings_found else None

    return StreamingResponse(
        stream_pharmacy_response(
            prompt=request.message,
            context=formatted_context,
            safety_warning=combined_warning,
        ),
        media_type="text/event-stream"
    )