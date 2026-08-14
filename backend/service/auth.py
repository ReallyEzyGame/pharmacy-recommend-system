from fastapi import FastAPI, Security, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from firebase_admin import credentials, firestore, auth
from core.firebase import db    # authentication database



def log_search_analytics(query: str, current_meds: list[str], top_results: list[dict], user_id: str):
    if db is None:
        return

    try:
        doc_ref = db.collection("search_logs").document()
        doc_ref.set({
            "user_id": user_id,
            "query": query,
            "current_medications_context": current_meds,
            "top_reccomendations": [med.get("med_name") for med in top_results[:3]],
            "timestamp": firestore.SERVER_TIMESTAMP 
        })
    except Exception as e:
        print(f'Failed to log to Firebase: {e}')


security = HTTPBearer(auto_error=False)

def get_current_user(credentials: HTTPAuthorizationCredentials = Security(security)):
    if not credentials:
        return "anonymous_user"

    token = credentials.credentials
    try:
        decode_token = auth.verify_id_token(token)
        return decode_token['uid']
    except Exception as e:
        print(f'Token verification failed: {e}')
        return "anonymous_user"