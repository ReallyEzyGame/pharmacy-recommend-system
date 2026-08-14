import firebase_admin
from firebase_admin import credentials, firestore

print("Connecting to Firebase...")
try: 
    cred = credentials('serviceAccountKey.json')
    firebase_admin.initialize_app(credential=cred)
    db = firestore.client()
    print("Firebase connected successfully")
except Exception as e:
    print(f'Firestore initialization skipped or failed: {e}')
    db = None