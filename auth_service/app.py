import os
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from dotenv import load_dotenv
from bson import ObjectId
from auth import generate_token, hashed_pass, check_pass
from db import get_collection
import pyotp
import qrcode
import io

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

    if 'mfa_secret' not in user or not user['mfa_secret']:
        mfa_secret = pyotp.random_base32()
        users_col.update_one({"_id": user["_id"]}, {"$set": {"mfa_secret": mfa_secret}})
        user['mfa_secret'] = mfa_secret

    totp = pyotp.TOTP(user['mfa_secret'])
    uri = totp.provisioning_uri(name=user["username"], issuer_name="Gui")
    img = qrcode.make(uri)
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)

    return send_file(buf, mimetype='image/png')

@app.route('/mfa-verify', methods=['POST'])
def mfa_verify():
    data = request.get_json()

    if not data or not data.get('username') or not data.get('password') or not data.get('mfaCode'):
        return jsonify({"message": "Usuario, contraseña o codigo MFA perdidos."}), 400

    users_col = get_collection()
    user = users_col.find_one({"username": data["username"]})

    if not user or not check_pass(user['password'], data['password']):
        return jsonify({"message": "Credenciales no validas."}), 401

    if not user['mfa_secret']:
        return jsonify({"message": "MFA no inicializado para este usuario."}), 400

    totp = pyotp.TOTP(user['mfa_secret'])
    if not totp.verify(data['mfaCode']):
        return jsonify({"message": "Codigo MFA no valido."}), 401

    token = generate_token(user['username'])
    return jsonify({
        "status": 200,
        "message": "Inicio de sesión exitoso",
        "token": token,
        "role": user.get("role", "usuario") 
    }), 200


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=PORT)