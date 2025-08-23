# Microservicios en Python

Proyecto de microservicios desarrollados en Python, incluyendo manejo de logs, APIs y conexión a bases de datos.

## Requisitos
- Python 3.10.12

## Dependencias
- flask
- flask-cors
- flask-limiter
- bcrypt
- PyJWT
- dotenv
- pymongo
- pandas
- requirements.txt

## Instalación y ejecución

### Paso 1: Crear entorno virtual
Linux/MacOS/Windows:
```bash
python -m venv "Nombre del entorno"
```
### Paso 2: Activar el entorno virtual
- Linux/MacOS:
```bash
source "Nombre del entorno"/bin/activate
```
- Windows:
```powershell
.\"Nombre del entorno"\Scripts\activate
```

### Paso 3: Instalar dependencias
- pip install flask
- pip install flask-cors
- pip install flask-limiter
- pip install bcrypt
- pip install PyJWT
- pip install python-dotenv
- pip install pymongo
- pip install pandas
- pip freeze > requirements.txt / pip install -r requirements.txt

### Paso 4: Desactivar entorno virtual
- Linux/MacOs/Windows: 
```bash
deactivate
```

### Paso 5: Iniciar microservicios
./start_service.sh


### Paso 5: Parar microservicios
./stop_service.sh

