# Sweet Rescue — Food Rescue Board

Final project for **CSS 225 Web Programming Fundamentals**, topic #17 **Food Rescue Board**, Team 17.

A bakery posts its unsold pastries in the evening at a discount. Customers reserve whole portions online and pick them up at the counter with a code before the deadline. Bakers manage items, the cashier hands out orders, and the owner sees revenue and manages staff roles.

## Tech stack

| Layer | Technologies |
|---|---|
| Frontend | HTML, CSS, vanilla JavaScript, Fetch API + async/await |
| Backend | Python, FastAPI, Pydantic v2 |
| Database | PostgreSQL, SQLAlchemy 2.x, Alembic |
| Security | JWT (PyJWT), Argon2 (argon2-cffi), backend role and ownership checks |
| Tests | pytest on a separate PostgreSQL database |

## Roles

| Action | Owner | Baker | Cashier | Customer |
|---|---|---|---|---|
| Browse the showcase | ✅ | ✅ | ✅ | ✅ |
| Create items | ✅ | ✅ | ❌ | ❌ |
| Edit / delete items | ✅ any | ✅ own only | ❌ | ❌ |
| Reserve / cancel own reservations | ❌ | ❌ | ❌ | ✅ |
| See all reservations and collect orders | ✅ | ❌ | ✅ | ❌ |
| Revenue and statistics | ✅ | ❌ | ❌ | ❌ |
| Change user roles | ✅ | ❌ | ❌ | ❌ |

Registration always creates a customer. A role sent by the client is ignored; staff roles are assigned only by the owner.

## Business rules

- Only whole portions can be reserved (`StrictInt`, `quantity > 0`).
- A reservation cannot exceed the available portions.
- Items cannot be reserved after `pickup_deadline`.
- One active reservation per user and item.
- Cancelling a reservation returns its portions to the showcase.
- Only an active reservation can be collected.
- `total_portions` cannot be reduced below the already reserved amount.
- An item with active or collected reservations cannot be deleted.
- The price is copied into the reservation (`unit_price`), so later price changes do not affect history or revenue.
- Race conditions: the item row is locked with `SELECT ... FOR UPDATE`, backed by `CHECK` constraints and a partial unique index in the database.

## Project structure

```
backend/
  app/
    models/       SQLAlchemy models
    schemas/      Pydantic schemas
    routers/      FastAPI endpoints
    services/     business logic
    config.py  database.py  security.py  deps.py  main.py
  alembic/        migrations
  tests/          automated tests
  seed.py         demo data
frontend/         HTML, CSS, JS, product photos in img/products
docs/ERD.md       ER diagram
```

## Setup

### 1. PostgreSQL

With Docker (creates `food_rescue` and `food_rescue_test`):

```bash
docker compose up -d
```

Or locally:

```bash
createdb food_rescue
createdb food_rescue_test
```

### 2. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # set your database credentials and JWT_SECRET
alembic upgrade head
python seed.py
uvicorn app.main:app --reload
```

App: http://localhost:8000  
API docs: http://localhost:8000/docs

The frontend is served by the same FastAPI server, no separate start is needed.

### Demo accounts (password for all: `password123`)

| Role | Email |
|---|---|
| Owner | islambek@sweetrescue.kz |
| Baker | asem@sweetrescue.kz |
| Cashier | yeraly@sweetrescue.kz |
| Customer | aru@mail.kz |
| Customer | dana@mail.kz |

## Tests

Tests run against the separate database from `TEST_DATABASE_URL`; the main database is never touched.

```bash
cd backend
pytest -v
```

Covered: database constraints (roles, prices, portions, one active reservation, unique codes), registration, login, requests without a token or with an invalid token, item creation, editing another baker's item rejected, validation, overbooking, expired items, cancellation restoring portions, duplicate reservations, cashier pickup, statistics access, role changes, concurrent reservations.

## API

| Method | Path | Access |
|---|---|---|
| POST | `/api/auth/register` | everyone |
| POST | `/api/auth/login` | everyone |
| GET | `/api/auth/me` | authenticated |
| GET | `/api/offers?available=&q=` | everyone |
| GET | `/api/offers/{id}` | everyone |
| GET | `/api/offers/manage` | owner, baker |
| POST | `/api/offers` | owner, baker |
| PATCH / DELETE | `/api/offers/{id}` | owner, author baker |
| POST | `/api/offers/{id}/reservations` | customer |
| GET | `/api/reservations/me` | customer |
| POST | `/api/reservations/{id}/cancel` | reservation author |
| GET | `/api/reservations?status=&code=` | owner, cashier |
| POST | `/api/reservations/{id}/collect` | owner, cashier |
| GET | `/api/stats` | owner |
| GET | `/api/users` | owner |
| PATCH | `/api/users/{id}/role` | owner |

## ER diagram

See [docs/ERD.md](docs/ERD.md).

## Manual test checklist

1. Aru reserves 2 portions, the showcase count goes down.
2. Aru tries to reserve more than available and gets an error.
3. Aru cancels, the portions come back.
4. Yeraly finds the reservation by code and collects it.
5. Islambek sees the revenue and changes a user's role.
6. Asem cannot edit another baker's item; a customer cannot open the owner dashboard.
7. After a page reload and a backend restart the data is still there.

## Contribution

Each member worked in a separate branch and merged it through a pull request: `feature/database` (Yeraly), `feature/backend-api` (Islambek), `feature/frontend` (Asem).


| Member | Contribution |
|---|---|
| Islambek | Backend API: authentication (Argon2, JWT), role and ownership checks, offers CRUD, reservation workflow, statistics, API tests |
| Asem | Frontend: all HTML pages, CSS and animations, responsive layout, accessibility, page scripts, product photos |
| Yeraly | Database: models, constraints, Alembic migration, seed data, database tests; frontend API client and auth integration; README and ERD |

## AI use statement

_To be filled in: which AI tools were used, for which parts, and what was reviewed and fixed manually._
