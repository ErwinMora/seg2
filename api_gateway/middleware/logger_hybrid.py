import os
import time
import logging
from flask import Response
from flask import request, g
from datetime import datetime
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_PATH = os.path.join(BASE_DIR, 'logs', 'response_gateway.log') 
os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

logging.basicConfig(
    filename=LOG_PATH,
    level=logging.INFO,
    format='[%(asctime)s] %(message)s'
)

# Configuración MongoDB Atlas
MONGO_URI = os.getenv('MONGO_DB_URL')
MONGO_DB_NAME = os.getenv('MONGO_DB')
MONGO_COLLECTION_NAME = os.getenv('MONGO_COLLECTION')

client = MongoClient(MONGO_URI)
db = client.get_database(MONGO_DB_NAME)
logs_collection = db.get_collection(MONGO_COLLECTION_NAME)


def before_request():
    g.start_time = time.time()
    g.timestamp = datetime.utcnow().isoformat()
    g.user = request.headers.get('X-User') or request.headers.get('Authorization', 'Anon')
    g.service = request.path.split('/')[1] if '/' in request.path else 'unknown'


def after_request(response):
    start_time = getattr(g, 'start_time', None)
    timestamp = getattr(g, 'timestamp', datetime.utcnow().isoformat())
    user = getattr(g, 'user', 'Anon')
    service = getattr(g, 'service', 'unknown')

    response_time = round(time.time() - start_time, 4) if start_time else 0.0

    # Log estructurado
    log_entry = {
        "timestamp": timestamp,
        "user": user,
        "service": service,
        "method": request.method,
        "path": request.path,
        "status": response.status_code,
        "response_time": response_time
    }

    # Guardar log local
    logging.info(
        f"[{timestamp}] User: {user} | Service: {service} | Method: {request.method} | "
        f"Path: {request.path} | Status: {response.status_code} | ResponseTime: {response_time}s"
    )

    # Guardar log en MongoDB Atlas
    try:
        logs_collection.insert_one(log_entry)
    except Exception as e:
        logging.error(f"No se pudo guardar log en MongoDB: {e}")

    return response


