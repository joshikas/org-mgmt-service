from app.db import get_master_db, get_client
from app.auth import hash_password

class OrgService:
    def __init__(self):
        self.master_db = get_master_db()
        self.client = get_client()
        self.orgs_coll = self.master_db["organizations"]

    async def org_exists(self, name: str) -> bool:
        return await self.orgs_coll.find_one({"organization_name": name}) is not None

    async def create_org(self, name: str, admin_email: str, admin_password: str):
        if await self.org_exists(name):
            raise ValueError("Organization already exists")
        collection_name = f"org_{name.lower()}"
        org_db = self.client[collection_name]
        await org_db["_meta"].insert_one({"created_at": True})
        hashed_pw = hash_password(admin_password)
        admin_doc = {"email": admin_email, "password": hashed_pw, "role": "admin"}
        await org_db["users"].insert_one(admin_doc)
        org_meta = {"organization_name": name, "collection_name": collection_name, "admin_email": admin_email, "created_at": True}
        await self.orgs_coll.insert_one(org_meta)
        return {k:v for k,v in org_meta.items() if k!="created_at"}

    async def get_org(self, name: str):
        return await self.orgs_coll.find_one({"organization_name": name}, {"_id": 0})

    async def delete_org(self, name: str):
        org = await self.orgs_coll.find_one({"organization_name": name})
        if not org:
            return False
        collection_name = org["collection_name"]
        self.client.drop_database(collection_name)
        await self.orgs_coll.delete_one({"organization_name": name})
        return True
