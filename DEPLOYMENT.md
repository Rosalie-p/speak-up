# Deployment

## Language choice
TypeScript/JavaScript was the earlier stack; for this project the API uses Python with FastAPI (language of our own choice) because it gives automatic validation, typed schemas and built-in interactive API docs.

## 1. Database (Neon)
Create a Neon project. Copy the direct (non-pooled) connection string, and change the start `postgresql://` to `postgresql+psycopg://`. Remove `&channel_binding=require` if present.

## 2. API on Render
1. New > Web Service > connect the GitHub repo. Root directory: `api`.
2. Build command: `pip install -r requirements.txt && alembic upgrade head`
3. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Environment: `DATABASE_URL`, `JWT_SECRET` (new random value), `CORS_ORIGINS` (your Vercel URL, no trailing slash), `PYTHON_VERSION=3.12.10`.
5. Commit the generated file in `api/alembic/versions/` first, so `alembic upgrade head` has a migration to run.
6. Seed once from the Render shell (or locally against Neon): `python -m app.seed`
7. Check `https://<service>.onrender.com/health` and `/docs`.

## 3. Client on Vercel
1. Import the repo. Root directory: `client`. Framework: Vite.
2. Environment variable: `VITE_API_URL=https://<service>.onrender.com`
3. Deploy, then add the Vercel URL to `CORS_ORIGINS` on Render and redeploy the API.

## Notes
- Render free services sleep after inactivity; the first request can take about a minute.
- Rotate the Neon password and JWT secret before deploying if they were ever shared.
- Remove or change the seeded development accounts in production.
