# User Service (E-commerce)

A FastAPI microservice for user management in an e-commerce application.
It handles user profiles, addresses and saved payment cards.
Orders and returns will be added later.

## Tech
- FastAPI
- PostgreSQL (in Docker)
- Raw SQL queries with psycopg2 (no ORM)

## Features
- **Users**: register (hashed passwords), get, update, deactivate (soft delete)
- **Addresses**: add, list, update, delete, set default
- **Cards**: add, list, delete, set default. Only a payment token, the brand, the last 4 digits and the expiry are stored (PCI DSS); full card numbers and CVV are never stored.

## How to run
```bash
docker compose up -d
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000/docs

## Testing
Import `postman/` into Postman, then create an environment with:
- `base_url` = `http://127.0.0.1:8000`
- `user_id` = `1`