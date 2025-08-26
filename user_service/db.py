import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URL = os.getenv("MONGO_DB_URL")
MONGO_DB_NAME = os.getenv("MONGO_DB_USER")           
MONGO_COLLECTION_NAME = os.getenv("MONGO_COLLECTION_USER")

client = None
db = None
collection = None

def init_db():
    global client, db, collection
    client = MongoClient(MONGO_URL)
    db = client.get_database(MONGO_DB_NAME)
    collection = db.get_collection(MONGO_COLLECTION_NAME)

    # --- Insertar usuarios de prueba si no existen ---
    if collection.count_documents({}) == 0:
        collection.insert_many([
            {"username": "Erwin", "email": "erwin@email.com", "password": "1234", "role": "admin"},
            {"username": "bob", "email": "bob@email.com", "password": "abcd", "role": "usuario"}
        ])
        print("Usuarios de prueba insertados en MongoDB.")

def get_collection():
    global collection
    if collection is None:
        init_db()
    return collection
