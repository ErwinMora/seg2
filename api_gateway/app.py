from flask import Flask, request, jsonify, Response
from flask_cors import CORS
from flask import make_response
import requests
import os
from dotenv import load_dotenv
from middleware.logger_hybrid import before_request, after_request
#from middleware.rate_limit import limiter

load_dotenv()

PORT = int(os.getenv('PORT'))
# URLs de microservicios
FRONTEND_URL = os.getenv('FRONTEND_URL', '*')
AUTH_SERVICE_URL = os.getenv('AUTH_SERVICE_URL')
USER_SERVICE_URL = os.getenv('USER_SERVICE_URL')
TASK_SERVICE_URL = os.getenv('TASK_SERVICE_URL')
GRAPH_SERVICE_URL = os.getenv('GRAPH_SERVICE_URL')

app = Flask(__name__)

# CORS global: aceptar todo
CORS(app, resources={r"/*": {"origins": FRONTEND_URL}}, supports_credentials=True)

# Middleware
def before_request_wrapper():
    if request.method == "OPTIONS":
        response = make_response("", 200)
        response.headers['Access-Control-Allow-Origin'] = FRONTEND_URL
        response.headers['Access-Control-Allow-Methods'] = "GET, POST, PUT, DELETE, OPTIONS"
        response.headers['Access-Control-Allow-Headers'] = "Content-Type, Authorization"
        response.headers['Access-Control-Allow-Credentials'] = "true"
        return response
    return before_request()

app.before_request(before_request_wrapper)
app.after_request(after_request)

# Proxy para microservicios
def proxy_request(service_url, path):
    url = f"{service_url}/{path}"
    headers = {key: value for key, value in request.headers if key.lower() != 'host'}
    
    if request.is_json:
        data = request.get_json()
        resp = requests.request(
            method=request.method,
            url=url,
            headers=headers,
            json=data,
            params=request.args
        )
    else:
        resp = requests.request(
            method=request.method,
            url=url,
            headers=headers,
            data=request.data,
            params=request.args
        )

    try:
        if 'application/json' in resp.headers.get('content-type', ''):
            response = Response(
                resp.text, 
                resp.status_code,
                content_type='application/json; charset=utf-8'
            )
        else:
            response = Response(resp.content, resp.status_code)
            
        # Copiar headers excepto los problemáticos
        for key, value in resp.headers.items():
            if key.lower() not in ['content-encoding', 'transfer-encoding', 'content-length']:
                response.headers[key] = value
                
        # Asegurar CORS headers
        response.headers['Access-Control-Allow-Origin'] = FRONTEND_URL
        response.headers['Access-Control-Allow-Credentials'] = 'true'
        
        return response
        
    except Exception as e:
        return jsonify({"error": f"Error procesando respuesta: {str(e)}"}), 502

# def proxy_request(service_url, path):
#     url = f"{service_url}/{path}"
#     headers = {key: value for key, value in request.headers if key.lower() != 'host'}
#     data = request.get_json(silent=True) if request.is_json else None
# 
#     try:
#         resp = requests.request(
#             method=request.method,
#             url=url,
#             headers=headers,
#             json=data,
#             params=request.args
#         )
#         response = Response(resp.content, resp.status_code)
#         for key, value in resp.headers.items():
#             if key.lower() != 'content-encoding':
#                 response.headers[key] = value
#         return response
#     except requests.exceptions.RequestException as e:
#         return jsonify({"error": f"Error al contactar con el servicio: {str(e)}"}), 502

# Rutas proxy (solo métodos normales; OPTIONS se maneja globalmente)
@app.route('/auth/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE'])
def auth_proxy(path):
    return proxy_request(AUTH_SERVICE_URL, path)

@app.route('/user/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE'])
def user_proxy(path):
    return proxy_request(USER_SERVICE_URL, path)

@app.route('/task/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE'])
def task_proxy(path):
    return proxy_request(TASK_SERVICE_URL, path)

@app.route('/graph/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE'])
def graph_proxy(path):
    return proxy_request(GRAPH_SERVICE_URL, path)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=PORT)
