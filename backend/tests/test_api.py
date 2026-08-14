# CHECK LATER ON
# error: must provide all service before using


# import pytest
# from httpx import AsyncClient, ASGITransport
# from main import app

# @pytest.mark.asyncio
# async def test_search_recommendations_unauthorized():
#     async with AsyncClient(
#         transport=ASGITransport(app=app), 
#         base_url="http://test") as ac:
#         response = await ac.post("/api/recommend", json={"query": "headache", "top_k": 3})
    
#     assert response.status_code in [401, 403]
