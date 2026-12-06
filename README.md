# Speak Up

A citizen reporting and transparency platform supporting **SDG 16: Peace, Justice and Strong Institutions**.
Citizens report corruption, abuse of power or poor public service, anonymously or logged in. Each report gets a
tracking code so progress can be followed without an account. Officers triage reports through a status lifecycle,
and a public dashboard shows how many reports are resolved and how fast.

SDG targets served: **16.5** (reduce corruption), **16.6** (accountable institutions), **16.10** (public access to information).

## Stack
- API: Python 3.12, FastAPI, SQLAlchemy 2, Alembic, PostgreSQL (Neon), JWT + bcrypt, pytest
- Client: React 18 + Vite, React Router
- Deploy: Render (API), Vercel (client)

## Features
| Area | What it does |
|---|---|
| Roles | citizen, officer, admin (enforced on the server) |
| Reports | category, description, county, anonymous flag, tracking code (`SU-XXXXXXXX`) |
| Lifecycle | SUBMITTED -> UNDER_REVIEW -> INVESTIGATING -> RESOLVED, or DISMISSED, with full history |
| Public | track by code, stats dashboard (by status, by category, average days to resolve) |
| Officer | queue with filters, status updates with notes |

Anonymous reports store no reporter id at all, so there is nothing to leak.

## Run locally
```powershell
cd api
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env      # then edit DATABASE_URL and JWT_SECRET
alembic revision --autogenerate -m "initial tables"
alembic upgrade head
python -m app.seed
uvicorn app.main:app --reload
```
API docs: http://127.0.0.1:8000/docs

```powershell
cd client
copy .env.example .env
npm install
npm run dev
```
Client: http://localhost:5173

Development logins (seeded): `admin@speakup.test / Admin123!`, `officer@speakup.test / Officer123!`, `citizen@speakup.test / Citizen123!`.
Change or remove these in production.

## Tests
```powershell
cd api
pytest -v
```
Tests use an in-memory SQLite database, so no Neon connection is needed. They cover the status transition rules, role checks,
the report lifecycle, anonymity of the public tracking view, and the average resolution days function.

## API summary
| Method | Path | Access |
|---|---|---|
| POST | /auth/register, /auth/login | public |
| GET | /auth/me | logged in |
| POST | /reports | public (reporter stored only if logged in and not anonymous) |
| GET | /reports/track/{code} | public |
| GET | /reports/mine | logged in |
| GET | /reports?status=&category=&county= | officer, admin |
| PATCH | /reports/{id}/status | officer, admin |
| GET | /stats | public |

## Screenshots
![Submit a report](docs/screenshots/submit.png)
![Tracking code issued](docs/screenshots/report-received.png)
![Track a report](docs/screenshots/track.png)
![Public dashboard](docs/screenshots/dashboard.png)
![Officer queue](docs/screenshots/officer.png)
![API docs](docs/screenshots/swagger.png)
