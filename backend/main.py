from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from firebase_admin import firestore
from service.auth import get_current_user
from core.firebase import db
from router.drug_search import router as drug_search_router
from router.drug_consultation import router as drug_chat_router



app = FastAPI(title="Medicine Reccomendation API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


app.include_router(drug_search_router)
app.include_router(drug_chat_router)


@app.get("api/history")
async def get_user_history(user_id: str=Depends(get_current_user)):
    if user_id == "anonymous_user":
        return {"status": "success", "history": []}

    if db is None:
        return {
            "status": "error",
            "message": "Database not connected",
            "history": []
        }

    try:
        docs = db.collection("search_logs")\
            .where("user_id", "==", user_id)\
            .order_by("timestamp", direction=firestore.Query.DESCENDING)\
            .limit(5)\
            .stream()

        history = []
        for doc in docs:
            data = doc.to_dict()
            if "timestamp" in data and data["timestamp"]:
                data["timestamp"] = data["timestamp"].isoformat()
            history.append(data)

        return {"status": "success", "history": history}
    except Exception as e:
        print(f"Error fetching history: {e}")
        return {"status": "error", "message": "Could not retrieve history", "history": []}


@app.get('/health')
def get_health():
    return {
        "status": "good",
        "health": "Connection to frontend worked perfectly fine",
        "status_code": 200
    }

@app.get('/')
def get_status():
    return {
        "status": "Ok",
        "status_code": 200
    }