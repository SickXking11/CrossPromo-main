import motor.motor_asyncio
from .. import DATABASE_NAME, REQ_DB

class Database:
    
    def __init__(self, uri, database_name):
        self._client = motor.motor_asyncio.AsyncIOMotorClient(uri)
        self.db = self._client[database_name]
        self.req = self.db.reqs

    async def add_req(self, user_id):
        user = await req_db.get_req(int(user_id))
        if user:
            return
        await self.req.insert_one({"user_id": int(user_id)})
        return
          
    async def get_req(self, user_id):
        return await self.req.find_one({"user_id": int(user_id)})
        
    async def get_all_req_count(self): 
        count = 0
        async for req in self.req.find({}):
            count += 1
        return count
        
    async def delete_all_reqs(self):
        await self.req.delete_many({})



req_db = Database(REQ_DB, DATABASE_NAME)
