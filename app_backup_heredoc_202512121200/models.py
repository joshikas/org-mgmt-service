from pydantic import BaseModel, Field, EmailStr

class OrgCreate(BaseModel):
    organization_name: str = Field(..., min_length=3)
    email: EmailStr
    password: str = Field(..., min_length=6)

class OrgResponse(BaseModel):
    organization_name: str
    collection_name: str
    admin_email: EmailStr

class AdminLogin(BaseModel):
    email: EmailStr
    password: str

class AdminToken(BaseModel):
    access_token: str
    token_type: str = "bearer"
