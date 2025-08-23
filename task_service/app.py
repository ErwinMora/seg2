from flask import Flask, jsonify, request
from db import init_db, get_collection
from dotenv import load_dotenv
from bson import ObjectId
from bson.errors import InvalidId
#import os

app = Flask(__name__)

load_dotenv()
#PORT = int(os.getenv('PORT', 5003))

# Inicializar conexión a la DB
init_db()

# --- Rutas de tareas ---
@app.route('/tasks-get', methods=['GET'])
def get_tasks():
    tasks_col = get_collection()
    tasks = list(tasks_col.find({"isalive": 1}))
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
    data = request.get_json()
    required_fields = ["name", "description", "created_at", "dead_line", "status"]
    if not data or not all(field in data for field in required_fields):
        return jsonify({"error": "Faltan campos requeridos"}), 400

    tasks_col = get_collection()
    data["isalive"] = data.get("isalive", 1)

    result = tasks_col.insert_one(data)
    data["_id"] = str(result.inserted_id)

    return jsonify(data), 201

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
    tasks_col = get_collection()  # ✅ Sin parámetros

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
    app.run(port=5003, debug=True)


"""
@app.route('/tasks-update/<task_id>', methods=['PUT'])
def update_task(task_id):
    from bson import ObjectId
    data = request.get_json()
    tasks_col = get_collection()

    task = tasks_col.find_one({"_id": ObjectId(task_id)})
    if not task:
        return jsonify({"error": "Tarea no encontrada"}), 404

    update_data = {**task, **data}
    tasks_col.update_one({"_id": ObjectId(task_id)}, {"$set": update_data})

    return jsonify({"status": 200, "message": "Tarea actualizada"}), 200


@app.route('/tasks-delete/<task_id>', methods=['DELETE'])
def delete_task(task_id):
    from bson import ObjectId
    tasks_col = get_collection()
    task = tasks_col.find_one({"_id": ObjectId(task_id)})
    if not task:
        return jsonify({"error": "Tarea no encontrada"}), 404

    tasks_col.delete_one({"_id": ObjectId(task_id)})
    return jsonify({"status": 200, "message": "Tarea eliminada"}), 200
"""