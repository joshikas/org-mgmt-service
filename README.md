Organization Management Service

A backend service built with FastAPI and MongoDB that supports creating and managing organizations using a multi-tenant architecture.
Each organization receives its own dynamic MongoDB collection, while a Master Database stores global metadata and admin credentials.

Features Implemented
Core Functionalities

Create an organization with a dedicated collection (org_<organization_name>)

Store organization metadata in the Master Database

Create admin user with hashed password (pbkdf2_sha256)

Admin login with JWT authentication

Get organization metadata

Update organization details and migrate data if name changes

Delete organization with authentication

Health check endpoints for routers
API Endpoints

1.POST	/org/create	 Create a new organization and admin
2.GET	/org/get	 Fetch organization metadata
3.PUT	/org/update	 Update organization + migrate collection
4.DELETE /org/delete Delete organization (JWT required)
5.POST	/admin/login Authenticate admin and return JWT
6.GET	/org/ping	 Organization router health check
7.GET	/admin/ping	 Admin router health check


Environment Setup

Create a .env file in the project root:

MONGO_URI=mongodb://mongo:27017
MASTER_DB=master_db
JWT_SECRET=<your-secret>
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60


Generate a secure JWT secret:

python - <<'EOF'
import secrets; print(secrets.token_urlsafe(32))
EOF


Install dependencies:

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

Running With Docker (Recommended)
Build and start the service:
docker compose build
docker compose up -d

View logs:
docker compose logs app --tail=100

Check running containers:
docker compose ps

Running Locally (Without Docker)
uvicorn app.main:app --reload --host 127.0.0.1 --port 8001

API Testing Examples
Create Organization
curl -X POST "http://localhost:8001/org/create" \
  -H "Content-Type: application/json" \
  -d '{"organization_name":"acme","email":"admin@acme.com","password":"Secret1"}'

Admin Login
curl -X POST "http://localhost:8001/admin/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@acme.com","password":"Secret1"}'

OpenAPI Documentation

Visit:
http://localhost:8001/docs

High-Level Architecture Diagram
                  ┌──────────────────────┐
                  │     FastAPI App      │
                  └─────────┬────────────┘
                            │
                            ▼
              ┌────────────────────────────┐
              │       Master Database       │
              └─────────┬───────────┬──────┘
                        │           │
                        ▼           ▼
            ┌────────────────┐   ┌────────────────┐
            │ org_acme       │   │ org_xyz        │
            └────────────────┘   └────────────────┘

Design Notes

Each organization receives its own collection → Clean multi-tenant isolation

Central metadata registry in Master DB → Simple scaling and management

JWT-based authentication → Secure access control

Password hashing with Passlib → Safe credential storage

Async MongoDB driver (Motor) → High concurrency

Routers + Services structure → Easy to maintain and extend