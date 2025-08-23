import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

# Variables desde .env
MONGO_DB_URL = os.getenv("MONGO_DB_URL")
MONGO_DB = os.getenv("MONGO_DB_USER")
MONGO_COLLECTION = os.getenv("MONGO_COLLECTION_USER")

# Cliente global
client = MongoClient(MONGO_DB_URL)

def get_db():
    return client[MONGO_DB]

def get_collection():
    db = get_db()
    return db[MONGO_COLLECTION]
