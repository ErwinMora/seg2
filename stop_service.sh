#! /bin/bash
LOG_DIR="${PWD}/logs"

stop_service() {
    local service_name="$1"
    local pid_file="$LOG_DIR/$service_name.pid"

    if [ -f "$pid_file" ]; then
    local pid
    pid=$(cat "$pid_file")
    if ps -p "$pid" > /dev/null; then
        echo "Deteniendo $service_name (PID: $pid)..."
        kill "$pid"
        rm "$pid_file"
        else
            echo "No se encontró un proceso activo para $service_name"
            rm "$pid_file"
        fi
    else
        echo "No se encontró el archivo PID para $service_name"
    fi
} 

# Detener los microservicios
stop_service "api_gateway"
stop_service "auth_service"
stop_service "user_service"
stop_service "task_service"
stop_service "graph_service"