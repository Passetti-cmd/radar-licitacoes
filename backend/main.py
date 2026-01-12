from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import Base, engine
from routes import auth, users, keywords, matches
from routes.robot import router as robot_router  
from routes.licitacoes import router as licitacoes_router
from routes.auth_recovery import router as auth_recovery_router
from routes.dashboard import router as dashboard_router
from routes.ai import router as ai_router
from routes.tasks import router as tasks_router
from routes.proposals import router as proposals_router
from routes.documents import router as documents_router
from routes.export import router as export_router

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Public Tender Radar API",
    description="AI-powered public tender monitoring and matching platform",
    version="1.0.0"
)

# CORS configuration
# In production, set ALLOWED_ORIGINS in .env file
import os
allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:3001").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in allowed_origins],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Routes
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/users", tags=["Users"])
app.include_router(keywords.router, prefix="/keywords", tags=["Keywords"])
app.include_router(matches.router, prefix="/matches", tags=["Matches"])
app.include_router(robot_router, prefix="/robot", tags=["Scraper"])  
app.include_router(licitacoes_router, prefix="/licitacoes", tags=["Tenders"])
app.include_router(auth_recovery_router, prefix="/auth", tags=["Password Recovery"])
app.include_router(dashboard_router, prefix="/dashboard", tags=["Dashboard"])
app.include_router(ai_router, prefix="/ai", tags=["AI"])
app.include_router(tasks_router, prefix="/tasks", tags=["Tasks"])
app.include_router(proposals_router, prefix="/proposals", tags=["Proposals"])
app.include_router(documents_router, prefix="/documents", tags=["Documents"])
app.include_router(export_router, prefix="/export", tags=["Export"])

@app.get("/")
def root():
    return {"message": "Public Tender Radar API is running!", "version": "1.0.0"}
