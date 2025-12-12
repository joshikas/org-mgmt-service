# app/routers/admin.py
from fastapi import APIRouter, HTTPException, status
from app.models import AdminLogin, AdminToken
from app.db import get_client, get_master_db
from app.services.org_service import OrgService
from app.auth import verify_password, create_access_token

router = APIRouter(prefix="/admin", tags=["admin"])

_client = get_client()
_master_db = get_master_db()
service = OrgService(client=_client, master_db=_master_db.name)


@router.post("/login", response_model=AdminToken)
async def admin_login(payload: AdminLogin):
    """
    Accepts admin email and password; returns JWT with org_id in claims.
    """
    user = await service.get_admin_user(payload.email)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    # user doc contains 'password' and 'organization_id' (string)
    if not verify_password(payload.password, user.get("password", "")):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    # create token (subject = email, org_id = organization id)
    token = create_access_token(subject=user["email"], org_id=user["organization_id"])
    return {"access_token": token, "token_type": "bearer"}


@router.get("/ping")
async def ping_admin():
    return {"msg": "admin router alive"}
