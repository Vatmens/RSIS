from motor.motor_asyncio import AsyncIOMotorClient
import os

# URL підключення (замініть на свій, якщо треба)
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
DB_NAME = "lab4_db"

client = AsyncIOMotorClient(MONGO_URL)
db = client[DB_NAME]

# Колекції
users_collection = db["users"]
notes_collection = db["notes"]

# Helper для перевірки підключення (можна викликати при старті)
async def check_db_connection():
    try:
        await client.server_info()
        print(f"Connected to MongoDB: {DB_NAME}")
    except Exception as e:
        print(f"Error connecting to MongoDB: {e}")