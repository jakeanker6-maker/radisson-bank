from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional
import os

ATLAS_URI = "mongodb+srv://brockbailey706_db_user:VAjJy8CSr9N9wYBi@cluster0.mzeaxhl.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"

class Database:
    client: Optional[AsyncIOMotorClient] = None

    async def connect(self):
        uri = os.environ.get("MONGODB_URI", ATLAS_URI)
        self.client = AsyncIOMotorClient(uri)
        self.db = self.client["radisson_bank"]

    async def disconnect(self):
        if self.client:
            self.client.close()

db = Database()