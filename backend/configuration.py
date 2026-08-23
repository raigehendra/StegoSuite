import os

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

uri = os.getenv("MONGO_URI")
db_name = os.getenv("MONGO_DB_NAME", "steganography")

if not uri:
    raise RuntimeError("MONGO_URI is not configured.")

client = MongoClient(uri, serverSelectionTimeoutMS=10000)
client.admin.command("ping")
print("Connected successfully")

db = client[db_name]

users_collection = db["users"]
image_collection = db["image_stego"]
audio_collection = db["audio_stego"]
history_collection = db["history"]
evaluation_collection = db["evaluations"]
