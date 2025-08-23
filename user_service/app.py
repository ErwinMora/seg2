from flask import Flask, jsonify, request
from db import init_db, get_collection
from dotenv import load_dotenv
import os
from bson import ObjectId

app = Flask(__name__)

load_dotenv()
PORT = int(os.getenv('PORT', 5002))

# Inicializar conexión con MongoDB
init_db()

# --- Rutas de usuarios ---
@app.route('/users', methods=['GET'])
def get_users():
    users_col = get_collection()
    users = list(users_col.find({}, {"username": 1}))
    for user in users:
        user["_id"] = str(user["_id"])
    return jsonify({"users": users}), 200


@app.route('/users/<user_id>', methods=['GET'])
def get_user(user_id):
    users_col = get_collection()
    user = users_col.find_one({"_id": ObjectId(user_id)}, {"username": 1})
    if not user:
        return jsonify({"error": "Usuario no encontrado"}), 404
    user["_id"] = str(user["_id"])
    return jsonify({"user": user}), 200


@app.route('/users', methods=['POST'])
def create_user():
    data = request.get_json()
    if not data or not all(k in data for k in ['username', 'password']):
        return jsonify({"error": "username y password son requeridos"}), 400

    users_col = get_collection()
    result = users_col.insert_one({
        "username": data["username"],
        "password": data["password"]
    })

    return jsonify({
        "_id": str(result.inserted_id),
        "username": data["username"]
    }), 201


@app.route('/users/<user_id>', methods=['PUT'])
def update_user(user_id):
    data = request.get_json()
    users_col = get_collection()
    user = users_col.find_one({"_id": ObjectId(user_id)})
    if not user:
        return jsonify({"error": "Usuario no encontrado"}), 404

    update_data = {
        "username": data.get("username", user["username"]),
        "password": data.get("password", user["password"])
    }

    users_col.update_one({"_id": ObjectId(user_id)}, {"$set": update_data})

    return jsonify({"message": "Usuario actualizado"}), 200


@app.route('/users/<user_id>', methods=['DELETE'])
def delete_user(user_id):
    users_col = get_collection()
    user = users_col.find_one({"_id": ObjectId(user_id)})
    if not user:
        return jsonify({"error": "Usuario no encontrado"}), 404

    users_col.delete_one({"_id": ObjectId(user_id)})
    return jsonify({"message": "Usuario eliminado"}), 200


if __name__ == '__main__':
    app.run(port=PORT, debug=True)
