# User Service (E-commerce)

A FastAPI microservice for user management in an e-commerce application.
It handles user profiles, addresses and saved payment cards, with JWT authentication.
Orders and returns will be added later.

## Tech
- FastAPI
- PostgreSQL (in Docker)
- Raw SQL queries with psycopg2 (no ORM)
- JWT authentication with PyJWT

## Features
- **Auth**: login with email and password returns a JWT access token (expires after 30 minutes)
- **Users**: register (hashed passwords), get, update, deactivate (soft delete)
- **Addresses**: add, list, update, delete, set default
- **Cards**: add, list, delete, set default. Only a payment token, the brand, the last 4 digits and the expiry are stored (PCI DSS); full card numbers and CVV are never stored.

## Security
- Passwords are hashed with PBKDF2-SHA256, a random salt and 100,000 iterations
- All queries are parameterised to prevent SQL injection
- Public endpoints: `GET /health`, `POST /users/` (register), `POST /auth/login`
- All other endpoints need a `Authorization: Bearer <token>` header
  - Missing, invalid or expired token → **401**
  - Accessing another user's data → **403**

## How to run
```bash
docker compose up -d
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # then set your own JWT_SECRET
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000/docs. Log in with `POST /auth/login`, then click **Authorize** and paste the token.

## Testing
Import the collection from `postman/` into Postman, then create an environment with:
- `base_url` = `http://127.0.0.1:8000`
- `user_id` = the id of the user you log in as
- `token` = (leave empty, the Login request fills it in)

Run the collection with the Collection Runner. It includes security tests that expect 401 and 403.