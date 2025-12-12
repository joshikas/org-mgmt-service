from app.db import get_client, get_master_db

class UserService:
    def __init__(self):
        self.client = get_client()
        self.master_db = get_master_db()
        self.orgs = self.master_db["organizations"]

    async def find_admin_by_email(self, email: str):
        org = await self.orgs.find_one({"admin_email": email})
        if not org:
            return None
        collection_name = org["collection_name"]
        org_db = self.client[collection_name]
        user = await org_db["users"].find_one({"email": email})
        if user:
            user["org_id"] = org["organization_name"]
        return user
