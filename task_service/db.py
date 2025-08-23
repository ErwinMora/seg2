import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_DB_URL")
MONGO_DB_NAME = os.getenv("MONGO_DB_TASK")
MONGO_COLLECTION_NAME = os.getenv("MONGO_COLLECTION_TASK")

client = None
db = None
collection = None

def init_db():
    global client, db, collection
    client = MongoClient(MONGO_URI)
    db = client.get_database(MONGO_DB_NAME)
    collection = db.get_collection(MONGO_COLLECTION_NAME)

def get_collection():
    global collection
    if collection is None:
        init_db()
    return collection
