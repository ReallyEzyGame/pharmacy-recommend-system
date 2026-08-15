import json
import numpy as np
from fastapi import BackgroundTasks, Depends
from core.ingest import es
from core.redis_cache import redis_client
from core.model import bi_encoder, cross_encoder
from service.auth import get_current_user, log_search_analytics
from utils.query_extractor import extract_search_keywords
from schemas.drug_search import RecommendRequest
from utils.ddi import check_ddi

async def query_recommendations(
    request: RecommendRequest,
    background_tasks: BackgroundTasks,
    user_id: str=Depends(get_current_user)):
    """Semantic vector search( kNN) for finding alternative medicines"""
    meds_string = ",".join(sorted(request.current_medications))
    cached_key = f"search:{request.query}:meds:{meds_string}"
    # Getting cache data if there is
    try:
        cached_data = await redis_client.get(cached_key)
        if cached_data:
            print("Cache hit! Returning fast result")
            results = json.loads(cached_data)
            return {"status": "success", "recommendation": results[:request.top_k]}
    except Exception as e:
        print(f'Redis cache error: {e}')

    # Extract Medical Keywords
    print("Cache miss. Generating vectors and searching Elasticsearch...")
    query_str = await extract_search_keywords(request.query.strip())
    query_vector = bi_encoder.encode(query_str).tolist()

    print(f"Query str: {query_str}")
    # Querying 
    response = es.search(
        index="medicines",
        query={
            "multi_match": {
                "query": query_str,
                "fields": ["med_name^15", "generic_name^5", "clean_ingredients^8", "disease_name^15", "drug_content^0.5"],
                "minimum_should_match": "30%",
                "fuzziness": "AUTO"
            }
        },
        knn={
            "field": "content_vector",
            "query_vector": query_vector,
            "k": max(request.top_k * 3, 10),
            "num_candidates": 50,
            # alternative for rrf
            "boost": 0.5    # optional: Lowers the vector score slightly so exact matches win
        },
        # Premium user only:)) but I don't have premium
        # rank={
        #     "rrf": {
        #         "window_size": 50,
        #         "num_candidates": 60
        #     }
        # },
        size=request.top_k,
        _source=["med_name", "disease_name", "generic_name", "clean_ingredients", "drug_manufacturer", "drug_content"]
    )

    hits = response["hits"]["hits"]
    if not hits:
        return {"status": "success", "recommendation": []}

    pairs = []
    for hit in hits:
        doc = hit["_source"]
        doc_text = f"{doc.get('med_name', '')} {', '.join(doc.get('clean_ingredients', []))} {doc.get('disease_name', '')} {doc.get('drug_content', '')}"
        pairs.append([query_str, doc_text])

    raw_score = cross_encoder.predict(pairs)
    confidence_score = (1.0 / (1 + np.exp(-raw_score)) * 100).round(1)
    # Cross-encoder Re-Ranking
    results = []
    for idx, hit in enumerate(hits):
        med = hit["_source"]
        med_ingredients = set(med.get('clean_ingredients', []))
        confidence = float(confidence_score[idx])
        # Check for keyword match
        med_name_match = query_str.lower() in med.get("med_name", "").lower()
        ingredient_match = any(query_str.lower() in ing for ing in med_ingredients)
        # Prioritize exact matches over semantic approximations
        if med_name_match or ingredient_match:
            match_type = "Exact Keyword Match"
            explanation = f"Direct match found for '{query_str}' in product details."
            confidence = min(confidence + 25.0, 99.9)
        elif confidence > 70:
            match_type = "High-Confidence Semantic Match"
            explanation = "AI identified a strong contextual match between your symptoms and this drug's indication."
        else:
            match_type = "Broad Semantic Match"
            explanation = "Matched based on broader chemical and functional similarity."

        med["explanation_metadata"] = {
            "relevance_score": f"{confidence}",
            "match_type": match_type,
            "reasoning": explanation
        }
        # Drug-Drug interaction check
        is_safe = check_ddi(request.current_ingredients, med_ingredients)
        if not is_safe:
            med["interaction_warning"] = "⚠️ High Risk: Interacts with one of your current medications."

        results.append(med)

    results.sort(key=lambda x: float(x["explanation_metadata"]["relevance_score"].replace("%", "")), reverse=True)
    final_recommendations = results[:request.top_k]
    # Set to redis
    try:
        await redis_client.setex(cached_key, 300, json.dumps(results))
    except Exception as e:
        print(f"Failed to save to Redis: {e}")

    background_tasks.add_task(log_search_analytics, request.query, request.current_medications, results, user_id)
    return {
        "status": "success",
        "recommendation": final_recommendations
    }
