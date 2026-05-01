# Mini API con Redis

## 1. Instalar dependencias
pip install -r requirements.txt

## 2. Tener Redis corriendo localmente
Debe estar disponible en:
- host: localhost
- puerto: 6379

## 3. Ejecutar la API
uvicorn main:app --reload

## 4. Probar en Swagger
http://127.0.0.1:8000/docs
