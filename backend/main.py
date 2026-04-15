import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .auth.routes import router as auth_router
from .routes.analyze import router as analyze_router
from .routes.history import router as history_router

# Create DB tables
# Usually handled by Alembic in production, but we keep it simple here
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Hybrid AI ATS Engine",
    version="2.0",
    description="Backend API for Resume Analysis with JWT Auth and PostgreSQL"
)

# Enable CORS for the local React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth_router)
app.include_router(analyze_router)
app.include_router(history_router)

@app.get("/")
def health_check():
    return {"status": "ok", "message": "Hybrid AI ATS Engine running."}
