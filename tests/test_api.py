import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.connection import Base, get_db
from app.main import app

# In-memory SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def test_full_workflow():
    # 1. Register user
    reg_res = client.post(
        "/auth/register",
        json={"username": "alice", "email": "alice@example.com", "password": "password123"},
    )
    assert reg_res.status_code == 201
    user_data = reg_res.json()
    assert user_data["username"] == "alice"

    # 2. Login to get token
    login_res = client.post(
        "/auth/token",
        data={"username": "alice", "password": "password123"},
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Create expense
    exp_res = client.post(
        "/expenses/",
        json={"name": "Groceries", "amount": 120.50, "category": "Food"},
        headers=headers,
    )
    assert exp_res.status_code == 201
    expense_json = exp_res.json()
    assert expense_json["name"] == "Groceries"
    assert expense_json["amount"] == 120.50
    assert "id" in expense_json

    # 4. Get all expenses
    get_exp_res = client.get("/expenses/", headers=headers)
    assert get_exp_res.status_code == 200
    assert len(get_exp_res.json()) >= 1

    # 5. Add salary
    import datetime
    current_year = datetime.datetime.now().year
    current_month = datetime.datetime.now().month

    sal_res = client.post(
        "/salaries/",
        json={"amount": 5000.0, "month": current_month, "year": current_year},
        headers=headers,
    )
    assert sal_res.status_code == 201
    sal_json = sal_res.json()
    assert sal_json["amount"] == 5000.0

    # 6. Get totals
    totals_res = client.get("/totals/", headers=headers)
    assert totals_res.status_code == 200
    totals_data = totals_res.json()
    assert totals_data["total_expenses"] == 120.50
    assert totals_data["total_salary"] == 5000.0
    assert totals_data["remaining_amount"] == 4879.50

    # 7. Get expenses by month
    exp_month_res = client.get(f"/expenses/month/{current_year}/{current_month}/", headers=headers)
    assert exp_month_res.status_code == 200
    assert len(exp_month_res.json()) >= 1
