from app.db import get_master_db
from app.auth import hash_password, verify_password


class UserService:
    def __init__(self):
        self.client = get_client()


async def find_admin_by_email(self, email: str):
# search across all org dbs for admin with this email by checking master metadata
    master = self.client.master_db if hasattr(self.client, 'master_db') else self.client['master_db']
    orgs = master['organizations']
    async for org in orgs.find({}):
        coll_name = org['collection_name']
        db = self.client[coll_name]
        user = await db['users'].find_one({'email': email})
        if user:
            # include org_id for token
            user['org_id'] = org['organization_name']
            return user
    return None


async def get_admin_by_org_and_email(self, org_collection: str, email: str):
    db = self.client[org_collection]
    return await db['users'].find_one({'email': email})