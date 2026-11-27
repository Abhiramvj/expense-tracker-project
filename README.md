# Expense Management Application

FastAPI application to track expenses, log monthly salaries, calculate financial balances, and protect endpoints with OAuth2 JWT authentication.

## Features
- **Authentication**: JWT token-based authentication (`/auth/register`, `/auth/token`, `/auth/me`).
- **Expenses**:
  - `POST /expenses/`: Create an expense (name, amount, category).
  - `GET /expenses/`: List expenses with optional filters (`category`, `day`, `week`, `month`, `year`).
  - `GET /expenses/month/{year}/{month}/`: Retrieve expenses for a specific month.
- **Salaries**:
  - `POST /salaries/`: Add or update salary for a specific month and year.
  - `GET /salaries/`: List salary records.
- **Totals**:
  - `GET /totals/`: Calculate total expenses, total salary, and remaining balance (optionally filtered by `year` and `month`).
- **Interactive Documentation**: Auto-generated Swagger UI at `/docs` and ReDoc at `/redoc`.

## Quickstart

1. Create a virtual environment and install dependencies:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. Set environment variables (create `.env`):
   ```env
   DATABASE_URL=sqlite:///./expenses.db
   SECRET_KEY=your_secret_key_here
   ```

3. Run the development server:
   ```bash
   uvicorn app.main:app --reload
   ```

4. Run tests:
   ```bash
   PYTHONPATH=. pytest
   ```
