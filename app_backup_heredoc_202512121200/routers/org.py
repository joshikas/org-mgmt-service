from fastapi import APIRouter, HTTPException, Depends
from app.models import OrgCreate, OrgResponse
from app.services.org_service import OrgService
from app.auth import get_current_admin

router = APIRouter(prefix="/org", tags=["org"])
service = OrgService()

@router.post("/create", response_model=OrgResponse)
async def create_org(payload: OrgCreate):
    try:
        org = await service.create_org(payload.organization_name, payload.email, payload.password)
        return OrgResponse(
            organization_name=org["organization_name"],
            collection_name=org["collection_name"],
            admin_email=org["admin_email"],
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/get")
async def get_org(organization_name: str):
    org = await service.get_org(organization_name)
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    return org

@router.delete("/delete")
async def delete_org(organization_name: str, current=Depends(get_current_admin)):
    if current.get("org_id") != organization_name:
        raise HTTPException(status_code=403, detail="Forbidden")
    ok = await service.delete_org(organization_name)
    if not ok:
        raise HTTPException(status_code=404, detail="Organization not found")
    return {"detail":"deleted"}
