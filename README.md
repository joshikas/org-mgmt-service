Organization Management Service (FastAPI + MongoDB)

A backend service for creating and managing organizations in a multi-tenant architecture, using FastAPI and MongoDB.

Features

Create, update, delete organizations

Dynamic MongoDB collection creation: org_<organization_name>

Secure admin account per organization

JWT-based authentication

Master database to store all organization metadata

Simple, modular service architecture

Tech Stack

FastAPI

MongoDB (with Motor async driver)

JWT Authentication

Passlib for secure password hashing

Docker & Docker Compose

How to Run (Docker)
docker compose up -d


Check running containers:

docker compose ps


Application runs at:

http://localhost:8001

Run Locally (Without Docker)
uvicorn main:app --reload --host 127.0.0.1 --port 8001

📝 Environment Variables

Create a .env file:

MONGO_URI=mongodb://mongo:27017
MASTER_DB=master_db
JWT_SECRET=<your-secret>
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

API Endpoints
➤ Create Organization

POST /org/create

Payload example:

{
  "organization_name": "acme",
  "email": "admin@acme.com",
  "password": "Secret1"
}

➤ Get Organization

GET /org/get?organization_name=acme

➤ Update Organization

PUT /org/update

➤ Delete Organization

DELETE /org/delete
Requires JWT token

➤ Admin Login

POST /admin/login

{
  "email": "admin@acme.com",
  "password": "Secret1"
}


Returns a JWT token.

API Docs

FastAPI auto-documentation:

http://localhost:8001/docs

Project Structure
app/
 ├── routers/
 ├── services/
 ├── models.py
 ├── auth.py
 ├── db.py
main.py
Dockerfile
docker-compose.yml
