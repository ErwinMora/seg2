import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from bson import ObjectId
from auth import generate_token, hashed_pass, check_pass
from db import get_collection  

load_dotenv()

PORT = int(os.getenv('PORT'))
FRONTEND_URL = os.getenv('FRONTEND_URL')

app = Flask(__name__)
CORS(app, origins=[FRONTEND_URL], supports_credentials=True)

@app.route('/register', methods=['POST'])
def register(): 
    data = request.get_json()
    if not data or not data.get('username') or not data.get('email') or not data.get('password'):
        return jsonify({
            "status": 400,
            "error": "El usuario no ingresó todos los datos."
        }), 400

    users_col = get_collection()
    if users_col.find_one({"username": data["username"], "email": data["email"]}):
        return jsonify({
            "status": 400,
            "error": "El usuario ya existe."
        }), 400

    pass_register = hashed_pass(data['password'])

    try:
        users_col.insert_one({
            "username": data['username'],
            "email": data['email'],
            "password": pass_register.decode('utf-8'),
            "role": "usuario"
        })
        return jsonify({
            'status': 201,
            'msg': 'Usuario registrado correctamente'
        }), 201
    except Exception as e:
        return jsonify({
            'status': 400,
            'msg': f'Registro fallido: {e}'
        }), 400

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({
            "status": 400,
            "error": "No puedes dejar las credenciales vacías"
        }), 400

    users_col = get_collection()
    user = users_col.find_one({"username": data["username"]})

    if user and check_pass(user['password'], data['password']):
        token = generate_token(user['username'])
        return jsonify({
            "status": 200,
            "message": "Inicio de sesión exitoso",
            "token": token,
            "role": user.get("role", "usuario") 
        }), 200

    return jsonify({"status": 401, "error": "Credenciales incorrectas"}), 401


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=PORT)

"""
@app.route('/register', methods=['POST'])
def register(): 
    data = request.get_json()
    if not data or not data.get('username') or not data.get('email') or not data.get('password'):
        return jsonify({
            "status": 400,
            "error": "El usuario no ingresó todos los datos."
        }), 400

    users_col = get_collection()
    if users_col.find_one({"username": data["username"], "email": data["email"]}):
        return jsonify({
            "status": 400,
            "error": "El usuario ya existe."
        }), 400

    pass_register = hashed_pass(data['password'])

    try:
        users_col.insert_one({
            "username": data['username'],
            "email": data['email'],
            "password": pass_register.decode('utf-8'),
            "role": "usuario"
        })
        return jsonify({
            'status': 201,
            'msg': 'Usuario registrado correctamente'
        }), 201
    except Exception as e:
        return jsonify({
            'status': 400,
            'msg': f'Registro fallido: {e}'
        }), 400


@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({
            "status": 400,
            "error": "No puedes dejar las credenciales vacías"
        }), 400

    users_col = get_collection()
    user = users_col.find_one({"username": data["username"]})

    if user and check_pass(user['password'], data['password']):
        token = generate_token(user['username'])
        return jsonify({
            "status": 200,
            "message": "Inicio de sesión exitoso",
            "token": token
        }), 200

    return jsonify({"status": 401, "error": "Credenciales incorrectas"}), 401
"""