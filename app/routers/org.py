from fastapi import APIRouter, Depends, HTTPException
from app.services.org_service import OrgService

from app.models import OrgCreate, OrgResponse, OrgGetResponse, OrgUpdate
from app.db import get_client, get_master_db
from app.services.org_service import OrgService
from app.auth import get_current_admin

router = APIRouter(prefix="/org", tags=["org"])

# instantiate service with actual client + master db name
_client = get_client()
_master_db = get_master_db()
service = OrgService(client=_client, master_db=_master_db.name)


@router.post("/create", response_model=OrgResponse)
async def create_org(payload: OrgCreate):
    """
    Create an organization:
      - creates a dynamic collection `org_<name>`
      - creates admin user in master users collection
      - inserts metadata into master organizations collection
    """
    try:
        res = await service.create_org(payload.organization_name, payload.email, payload.password)
        return res
    except HTTPException:
        raise
    except Exception as e:
        # generic 500 fallback
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/get", response_model=OrgGetResponse)
async def get_org(organization_name: str):
    try:
        org = await service.get_org(organization_name)
        # convert _id to id if present
        if "_id" in org:
            org["id"] = str(org["_id"])
            org.pop("_id", None)
        return org
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/update")
async def update_org(payload: OrgUpdate):
    """
    Update org admin email/password. (Does not rename the org itself.)
    If you need rename+collection migration, that would require:
      - create new collection
      - copy data
      - update master metadata
    This endpoint updates admin credentials and admin_email metadata.
    """
    try:
        await service.update_org(payload.organization_name, payload.email, payload.password)
        return {"detail": "Organization updated"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/delete")
async def delete_org(organization_name: str, current: dict = Depends(get_current_admin)):
    """
    Delete an organization.
    Authorization: token must belong to admin of the organization to be deleted.
    get_current_admin returns {"sub": <email>, "org_id": <org_id>} from JWT.
    """
    caller_org_id = current.get("org_id")
    try:
        result = await service.delete_org(organization_name, caller_org_id)
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/ping")
async def ping_org():
    return {"msg": "org router alive"}
