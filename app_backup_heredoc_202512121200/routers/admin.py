from fastapi import APIRouter, HTTPException
from app.models import AdminLogin, AdminToken
from app.services.user_service import UserService
from app.auth import create_access_token, verify_password

router = APIRouter(prefix="/admin", tags=["admin"])
user_service = UserService()

@router.post("/login", response_model=AdminToken)
async def admin_login(payload: AdminLogin):
    user = await user_service.find_admin_by_email(payload.email)
    if not user or not verify_password(payload.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token(subject=user["email"], org_id=user["org_id"])
    return {"access_token": token}
