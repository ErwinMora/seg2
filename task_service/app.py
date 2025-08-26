from flask import Flask, jsonify, request
from db import init_db, get_collection
from dotenv import load_dotenv
from bson import ObjectId
from bson.errors import InvalidId
import os
from utils.jwt_utils import decode_token

app = Flask(__name__) 

load_dotenv()
PORT = int(os.getenv('PORT'))

init_db()

@app.route('/tasks-get', methods=['GET'])
def get_tasks():
    tasks_col = get_collection()
    tasks = list(tasks_col.find({"isalive": 1}))
    for task in tasks:
        task["_id"] = str(task["_id"]) 
    return jsonify({"status": 200, "tasks": tasks}), 200

"""
@app.route('/tasks-get-user', methods=['GET'])
def get_tasks_user(current_user):
    tasks_col = get_collection()

    tasks = list(tasks_col.find({
        "isalive": 1,
        "username": current_user
    }))

    for task in tasks:
        task["_id"] = str(task["_id"])

    return jsonify({"status": 200, "tasks": tasks}), 200
"""

@app.route('/tasks-get-user', methods=['GET'])
def get_tasks_user():
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return jsonify({"status": 401, "error": "Token requerido"}), 401

    token = auth_header.split(" ")[1]
    user_data = decode_token(token) 
    if not user_data:
        return jsonify({"status": 401, "error": "Token inválido"}), 401

    username = user_data['username']

    tasks_col = get_collection()
    tasks = list(tasks_col.find({
        "isalive": 1,
        "username": username
    }))

    for task in tasks:
        task["_id"] = str(task["_id"])

    return jsonify({"status": 200, "tasks": tasks}), 200


@app.route('/tasks/<task_id>', methods=['GET'])
def get_task(task_id):
    from bson import ObjectId
    tasks_col = get_collection()
    task = tasks_col.find_one({"_id": ObjectId(task_id), "isalive": 1})
    if not task:
        return jsonify({"error": "Tarea no encontrada"}), 404
    task["_id"] = str(task["_id"])
    return jsonify({"task": task}), 200


@app.route('/tasks-create', methods=['POST'])
def create_task():
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return jsonify({"status": 401, "error": "Token requerido"}), 401

    token = auth_header.split(" ")[1]
    user_data = decode_token(token)
    if not user_data:
        return jsonify({"status": 401, "error": "Token inválido o expirado"}), 401

    data = request.get_json()
    required_fields = ["name", "description", "created_at", "dead_line", "status"]
    if not data or not all(field in data for field in required_fields):
        return jsonify({"error": "Faltan campos requeridos"}), 400

    tasks_col = get_collection()

    data["username"] = user_data["username"]
    data["isalive"] = data.get("isalive", 1)

    result = tasks_col.insert_one(data)
    data["_id"] = str(result.inserted_id)

    return jsonify({"status": 201, "msg": "Tarea creada exitosamente", "task": data}), 201



@app.route('/tasks-update/<task_id>', methods=['PUT'])
def update_task(task_id):
    from bson import ObjectId
    data = request.get_json()
    tasks_col = get_collection()

    try:
        result = tasks_col.update_one(
            {"_id": ObjectId(task_id)},
            {"$set": data}
        )
        if result.matched_count == 0:
            return jsonify({"status": 404, "message": "Tarea no encontrada", "error": "Tarea no encontrada"}), 404

        return jsonify({"status": 200, "message": "Tarea actualizada correctamente"}), 200
    except Exception as e:
        return jsonify({"status": 404, "error": str(e)}), 400


@app.route('/tasks-delete/<task_id>', methods=['DELETE'])
def delete_task(task_id):
    tasks_col = get_collection()

    try:
        task_id = task_id.strip()
        
        if not ObjectId.is_valid(task_id):
            return jsonify({"status": 400, "error": "ID de tarea inválido"}), 400

        result = tasks_col.delete_one({"_id": ObjectId(task_id)})

        if result.deleted_count == 0:
            return jsonify({"status": 404, "error": "Tarea no encontrada"}), 404

        return jsonify({"status": 200, "message": "Tarea eliminada"}), 200

    except Exception as e:
        import traceback
        print(traceback.format_exc())
        return jsonify({"status": 500, "error": f"Error al eliminar: {e}"}), 500



if __name__ == '__main__':
    app.run(host='0.0.0.0', port=PORT)

"""

@app.route('/tasks-get-user', methods=['GET'])
def get_tasks_user():
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return jsonify({"status": 401, "error": "Token requerido"}), 401

    token = auth_header.split(" ")[1]
    user_data = decode_token(token)
    if not user_data:
        return jsonify({"status": 401, "error": "Token inválido o expirado"}), 401

    tasks_col = get_collection()

    tasks = list(tasks_col.find({
        "isalive": 1,
        "username": user_data["username"]
    }))

    for task in tasks:
        task["_id"] = str(task["_id"])

    return jsonify({"status": 200, "tasks": tasks}), 200


@app.route('/tasks-get-user', methods=['GET'])
def get_tasks_user():
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer"):
        return jsonify({"status": 401, "error": "Token requerido"}), 401

    token = auth_header.split(" ")[1]
    user_data = decode_token(token)
    if not user_data:
        return jsonify({"status": 401, "error": "Token inválido o expirado"}), 401

    tasks_col = get_collection()

    tasks = list(tasks_col.find({
        "isalive": 1,
        "username": user_data["username"]
    }))

    for task in tasks:
        task["_id"] = str(task["_id"])

    return jsonify({"status": 200, "tasks": tasks}), 200
"""