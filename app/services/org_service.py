# app/services/org_service.py
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorClient
from fastapi import HTTPException, status
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["pbkdf2_sha256", "bcrypt"], deprecated="auto")


class OrgService:
    """
    Service responsible for:
    - Creating organizations
    - Fetching organization data
    - Updating organization admin
    - Deleting org + dynamic org collection
    """

    def __init__(self, client: AsyncIOMotorClient, master_db: str = "master_db"):
        # allow either passing Database object or name; normalize to client + master_db_name
        self.client = client
        # if master_db argument is a Database object, derive name
        if hasattr(master_db, "name"):
            self.master_db_name = master_db.name
        else:
            self.master_db_name = master_db
        self.master = self.client[self.master_db_name]
        self.orgs = self.master["organizations"]
        self.users = self.master["users"]

    # --------------------------
    # Helper utilities
    # --------------------------

    @staticmethod
    def _collection_name(org_name: str) -> str:
        return f"org_{org_name.lower()}"

    @staticmethod
    def hash_password(password: str) -> str:
        return pwd_context.hash(password)

    @staticmethod
    def verify_password(plain: str, hashed: str) -> bool:
        return pwd_context.verify(plain, hashed)

    # --------------------------
    # 1. Create Organization
    # --------------------------

    async def create_org(self, org_name: str, email: str, password: str) -> dict:
        exists = await self.orgs.find_one({"organization_name": org_name})
        if exists:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Organization already exists.")

        org_collection_name = self._collection_name(org_name)

        # Create dynamic collection by performing a dummy insert/remove or create_collection
        # Motor allows db.create_collection but it may error if already exists; it's fine.
        try:
            await self.client[self.master_db_name].create_collection(org_collection_name)
        except Exception:
            # If create_collection fails because it exists, ignore; otherwise it's fine to continue
            pass

        # Insert metadata into master DB
        org_doc = {
            "organization_name": org_name,
            "collection_name": org_collection_name,
            "admin_email": email,
        }
        result = await self.orgs.insert_one(org_doc)

        # Create admin user
        hashed_pwd = self.hash_password(password)
        admin_doc = {
            "organization_id": str(result.inserted_id),
            "email": email,
            "password": hashed_pwd,
            "role": "admin"
        }
        await self.users.insert_one(admin_doc)

        return {
            "organization_name": org_name,
            "collection_name": org_collection_name,
            "admin_email": email
        }

    # --------------------------
    # 2. Fetch Organization
    # --------------------------

    async def get_org(self, org_name: str) -> Optional[dict]:
        org = await self.orgs.find_one({"organization_name": org_name})
        if not org:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found.")
        # remove internal _id when returning to API layer, but routers convert to id if needed
        return org

    # --------------------------
    # 3. Update Organization admin
    # --------------------------
    async def update_org(self, org_name: str, new_email: str, new_password: str) -> dict:
        org = await self.orgs.find_one({"organization_name": org_name})
        if not org:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found.")

        new_hashed = self.hash_password(new_password)

        # Update admin user (matching organization_id)
        await self.users.update_one(
            {"organization_id": str(org["_id"])},
            {"$set": {"email": new_email, "password": new_hashed}}
        )

        # Update metadata
        await self.orgs.update_one(
            {"_id": org["_id"]},
            {"$set": {"admin_email": new_email}}
        )

        return {"detail": "Organization updated"}

    # --------------------------
    # 4. Delete Organization
    # --------------------------

    async def delete_org(self, org_name: str, caller_org_id: str) -> dict:
        org = await self.orgs.find_one({"organization_name": org_name})
        if not org:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found.")

        # Only admin of *that* org can delete it
        if str(org["_id"]) != str(caller_org_id):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized to delete organization")

        # Drop dynamic org collection
        try:
            await self.client.drop_database(org["collection_name"])  # optional: drop database if used
        except Exception:
            # Best-effort: if drop_database isn't appropriate (you used same DB with collections),
            # try to drop the collection
            try:
                await self.client[self.master_db_name].drop_collection(org["collection_name"])
            except Exception:
                pass

        # Delete admin users
        await self.users.delete_many({"organization_id": str(org["_id"])})

        # Delete org metadata
        await self.orgs.delete_one({"_id": org["_id"]})

        return {"detail": "deleted"}

    # --------------------------
    # 5. Admin Login Helper
    # --------------------------
    async def get_admin_user(self, email: str):
        return await self.users.find_one({"email": email})
