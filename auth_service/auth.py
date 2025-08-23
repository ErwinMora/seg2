from datetime import datetime, timedelta
from flask import request, jsonify
from functools import wraps
import jwt
import bcrypt
import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv('SECRET_KEY')


# Generar token válido por 15 minutos
def generate_token(username):
    payload = {
        'username': username,
        'exp': datetime.utcnow() + timedelta(minutes=15)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")


# Hashear password
def hashed_pass(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())


# Verificar password
def check_pass(hashed_pass, user_pass):
    if isinstance(hashed_pass, str):
        hashed_pass = hashed_pass.encode('utf-8')
    return bcrypt.checkpw(user_pass.encode('utf-8'), hashed_pass)


# Decorador para proteger rutas con JWT
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization', '').split(' ')[-1]
        if not token:
            return jsonify({'status': 400, 'error': 'Necesitas un token'}), 400

        try:
            data = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
            current_user = data['username']
        except jwt.ExpiredSignatureError:
            return jsonify({'status': 401, 'error': 'Token expirado'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'status': 401, 'error': 'Token inválido'}), 401

        return f(current_user, *args, **kwargs)
    return decorated
