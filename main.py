# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import org, admin

app = FastAPI(title="OrgMgmtService")

# simple CORS for local testing (adjust origins for production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(org.router)
app.include_router(admin.router)


@app.get("/")
async def root():
    return {"status": "ok"}
