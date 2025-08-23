from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from pymongo import MongoClient
import os
import pandas as pd

load_dotenv()

PORT = int(os.getenv('PORT'))
FRONTEND_URL = os.getenv('FRONTEND_URL')
MONGO_DB_URL = os.getenv('MONGO_DB_URL')
MONGO_DB = os.getenv('MONGO_DB')
MONGO_COLLECTION = os.getenv('MONGO_COLLECTION')

app = Flask(__name__)
CORS(app, origins=[FRONTEND_URL],
     supports_credentials=True,
     methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
     allow_headers=["Content-Type", "Authorization"])

# Conexión a MongoDB
client = MongoClient(MONGO_DB_URL)
db = client[MONGO_DB]
logs_collection = db[MONGO_COLLECTION]  

# Endpoint para traer métricas
@app.route('/metrics', methods=['GET'])
def get_log_metrics():
    # Traer solo campos necesarios
    cursor = logs_collection.find(
        {},
        {"_id": 1, "timestamp": 1, "user": 1, "service": 1, "method": 1, "path": 1, "status": 1, "response_time": 1}
    )
    
    df = pd.DataFrame(list(cursor))
    
    if df.empty:
        return jsonify({"message": "No hay logs"}), 404

    # Métricas
    status_counts = df['status'].value_counts().to_dict()
    avg_response_time = df['response_time'].mean()
    min_response_time = df['response_time'].min()
    max_response_time = df['response_time'].max()
    path_counts = df['path'].value_counts()
    most_used_api = path_counts.idxmax()
    least_used_api = path_counts.idxmin()

    metrics = {
        "status_counts": status_counts,
        "avg_response_time": avg_response_time,
        "min_response_time": min_response_time,
        "max_response_time": max_response_time,
        "most_used_api": most_used_api,
        "least_used_api": least_used_api
    }

    return jsonify(metrics)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=PORT)
