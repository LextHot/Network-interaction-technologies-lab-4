import os
from motor.motor_asyncio import AsyncIOMotorClient

# Взять адрес из окружения Docker
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "students_db")

client = AsyncIOMotorClient(MONGO_URL)
database = client[DB_NAME]

# Создать коллекцию
students_collection = database.get_collection("students")