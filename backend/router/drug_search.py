from fastapi import BackgroundTasks, Depends, APIRouter
from core.ingest import es
from schemas.drug_search import RecommendRequest
from service.auth import get_current_user
from service.drug_search import query_recommendations


router = APIRouter(prefix="/api")


@router.get("/search")
async def keyword_search(q: str, limit: int = 10):
    """Lexical search for exact matches using BM25"""
    response = es.search(
        index="medicines",
        query={
            "multi_match": {
                "query": q,
                "fields": ["med_name^3", "generic_name", 'disease_name', 'drug_content']
            }
        },
        size=limit,
        _source=['med_name', 'disease_name', 'generic_name', 'drug_manufacturer', 'drug_content']
    )

    return {
        "status": "success",
        "results": [hit["_source"] for hit in response["hits"]["hits"]]
    }


@router.post("/recommend")
async def get_recommendations(
    request: RecommendRequest,
    background_tasks: BackgroundTasks,
    user_id: str=Depends(get_current_user)):
    """Semantic vector search( kNN) for finding alternative medicines"""
    return await query_recommendations(request, background_tasks, user_id)