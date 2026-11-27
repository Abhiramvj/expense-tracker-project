from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database.connection import Base, engine, get_db
from app.routers import auth, expenses, salary, totals


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure database tables exist
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Expense Management API",
    description="Track expenses, manage monthly salaries, and compute remaining balances with secure JWT authentication.",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth.router)
app.include_router(expenses.router)
app.include_router(salary.router)
app.include_router(totals.router)


@app.get("/", tags=["Health"])
def home():
    return {
        "message": "Welcome to Expense Management API!",
        "docs_url": "/docs",
        "version": "1.0.0",
    }


@app.get("/db-test", tags=["Health"])
def test_database(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT 1"))
    return {
        "message": "Database connected successfully!",
        "status": result.scalar(),
    }
