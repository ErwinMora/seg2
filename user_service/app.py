from http.client import InvalidURL
from flask import Flask, jsonify, request
from db import init_db, get_collection
from dotenv import load_dotenv
import os
from bson import ObjectId
from encript import hashed_pass
from bson.errors import InvalidId
from cryptography.fernet import Fernet

app = Flask(__name__)

load_dotenv()
PORT = int(os.getenv('PORT'))

init_db()

key = Fernet.generate_key()
cipher = Fernet(key)


@app.route('/users-get', methods=['GET'])
def get_users():
    users_col = get_collection()
    
    users = list(users_col.find({}, {"username": 1, "email": 1, "role": 1}))
    
    for user in users:
        user["_id"] = str(user["_id"])
    
    return jsonify({
        "status": 200,
        "users": users
    }), 200


@app.route('/users/<user_id>', methods=['GET'])
def get_user(user_id):
    users_col = get_collection()
    user = users_col.find_one({"_id": ObjectId(user_id)}, {"username": 1})
    if not user:
        return jsonify({"error": "Usuario no encontrado"}), 404
    user["_id"] = str(user["_id"])
    return jsonify({"user": user}), 200


@app.route('/users-create', methods=['POST'])
def create_user():
    data = request.get_json()
    required_fields = ["username", "email", "role", "password"]

    # Validar campos requeridos
    if not data or not all(field in data for field in required_fields):
        return jsonify({"error": "Faltan campos requeridos: username, email y password"}), 400

    users_col = get_collection() 

    hashed_password = hashed_pass(data["password"])

    # Insertar usuario con contraseña encriptada
    result = users_col.insert_one({
        "username": data["username"],
        "email": data["email"],
        "role": data["role"],
        "password": hashed_password.decode('utf-8') 
    })
    data["_id"] = str(result.inserted_id)

    return jsonify({
        "status": 201,
        "msg": "Usuario creado exitosamente",
        "_id": data["_id"],
        "username": data["username"],
        "email": data["email"],
        "role": data["role"]
    }), 201

@app.route('/users-update/<user_id>', methods=['PUT'])
def update_user(user_id):
    try:
        data = request.get_json()
        if not data:
            return jsonify({"status": 400, "error": "No se recibió JSON válido"}), 400

        try:
            obj_id = ObjectId(user_id)
        except InvalidURL:
            return jsonify({"status": 400, "error": "ID de usuario inválido"}), 400

        users_col = get_collection()
        user = users_col.find_one({"_id": obj_id})
        if not user:
            return jsonify({"status": 404, "error": "Usuario no encontrado"}), 404

        update_data = {
            "username": data.get("username", user.get("username")),
            "email": data.get("email", user.get("email")),
            "role": data.get("role", user.get("role")),
        }

        users_col.update_one({"_id": obj_id}, {"$set": update_data})

        return jsonify({"status": 200, "message": "Usuario actualizado"}), 200

    except Exception as e:
        print(f"Error al actualizar usuario: {e}")  # Para la consola del backend
        return jsonify({"status": 500, "error": "Error interno del servidor"}), 500


@app.route('/users-delete/<user_id>', methods=['DELETE'])
def delete_user(user_id):
    users_col = get_collection()
    try:
        user_id = user_id.strip()

        if not ObjectId.is_valid(user_id):
            return jsonify({"status": 400, "error": "ID de usuario inválido"}), 400

        result = users_col.delete_one({"_id": ObjectId(user_id)})

        if result.deleted_count == 0:
            return jsonify({"status": 404, "error": "Usuario no encontrado"}), 404

        return jsonify({"status": 200, "message": "Usuario eliminado"}), 200

    except Exception as e:
        import traceback
        print(traceback.format_exc())
        return jsonify({"status": 500, "error": f"Error al eliminar: {e}"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=PORT)




#@app.route('/users-update/<user_id>', methods=['PUT'])
#def update_user(user_id):
#    data = request.get_json()
#    users_col = get_collection()
#    user = users_col.find_one({"_id": ObjectId(user_id)})
#    if not user:
#        return jsonify({"status": 404,"error": "Usuario no encontrado"}), 404

#    update_data = {
#        "username": data.get("username", user["username"]),
#        "email": data.get("email", user["email"])
#    }

#    users_col.update_one({"_id": ObjectId(user_id)}, {"$set": update_data})

#    return jsonify({"status": 200,"message": "Usuario actualizado"}), 200


# @app.route('/users-delete/<user_id>', methods=['DELETE'])
# def delete_user(user_id):
#     users_col = get_collection()
#     user = users_col.find_one({"_id": ObjectId(user_id)})
#     if not user:
#         return jsonify({"error": "Usuario no encontrado"}), 404
# 
#     users_col.delete_one({"_id": ObjectId(user_id)})
#     return jsonify({"message": "Usuario eliminado"}), 200


# @app.route('/users-create', methods=['POST'])
# def create_user():
#     data = request.get_json()
#     if not data or not all(k in data for k in ['username', 'email', 'password']):
#         return jsonify({"error": "username, email y password son requeridos"}), 400
# 
#     users_col = get_collection()
#     result = users_col.insert_one({
#         "username": data["username"],
#         "email": data["email"],
#         "password": data["password"]
#     })

#     return jsonify({ "status": 201, "msg": "Usuario creado exitosamente", "_id": str(result.inserted_id), "username": data["username"], "email": data["email"]}), 201

