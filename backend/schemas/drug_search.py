from pydantic import BaseModel


class RecommendRequest(BaseModel):
    query: str
    top_k: int = 20
    current_medications: list[str] = []
    current_ingredients: list[str] = []      # ingridients of all drugs