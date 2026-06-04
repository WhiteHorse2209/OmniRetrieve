import bcrypt
from pymongo import MongoClient
import os

class DatabaseManager:
    def __init__(self, uri="mongodb://localhost:27017/", db_name="omniretrieve"):
        try:
            self.client = MongoClient(uri, serverSelectionTimeoutMS=5000)
            self.db = self.client[db_name]
            self.users = self.db["users"]
            # Verify connection
            self.client.server_info()
        except Exception as e:
            print(f"MongoDB Connection Error: {e}")
            self.db = None

    def register_user(self, username, password):
        if self.db is None:
            return False, "Database connection failed."
        
        if self.users.find_one({"username": username}):
            return False, "Username already exists."
        
        hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        self.users.insert_one({
            "username": username,
            "password": hashed_pw
        })
        return True, "User registered successfully."

    def authenticate_user(self, username, password):
        if self.db is None:
            return False, "Database connection failed."
        
        user = self.users.find_one({"username": username})
        if user and bcrypt.checkpw(password.encode('utf-8'), user["password"]):
            return True, "Authentication successful."
        
        return False, "Invalid username or password."
