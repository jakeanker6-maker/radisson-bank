from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional

class Database:
    client: Optional[AsyncIOMotorClient] = None

    async def connect(self):
        self.client = AsyncIOMotorClient("mongodb://localhost:27017")
        self.db = self.client["radisson_bank"]

    async def disconnect(self):
        if self.client:
            self.client.close()

db = Database()