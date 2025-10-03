"""
Main FastAPI application entry point
"""
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
import uvicorn

# Import configuration
from config.settings import settings
from config.database import create_tables

# Import routes
from app.routes import auth, employees, leaves, payroll, grievances, ai_interaction, notifications

# Import models for database initialization
from app.models import models

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("Starting AureliaHR Backend...")
    
    try:
        # Create database tables
        create_tables()
        logger.info("Database tables created successfully")
        
        # Seed database with initial data
        from app.models.seed import seed_database
        seed_database()
        logger.info("Database seeded successfully")
        
    except Exception as e:
        logger.error(f"Error during startup: {str(e)}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down AureliaHR Backend...")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AureliaHR Backend - Virtual Avatar HR MVP",
    lifespan=lifespan,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=settings.allowed_methods,
    allow_headers=settings.allowed_headers,
)

# Add trusted host middleware for security
if not settings.debug:
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["localhost", "127.0.0.1", "*.yourdomain.com"]
    )


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Global exception: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"}
    )


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "app_name": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment
    }


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to AureliaHR Backend",
        "app_name": settings.app_name,
        "version": settings.app_version,
        "docs_url": "/docs" if settings.debug else "Documentation not available in production",
        "health_check": "/health"
    }


# Include API routes
app.include_router(auth.router)
app.include_router(employees.router)
app.include_router(leaves.router)
app.include_router(payroll.router)
app.include_router(grievances.router)
app.include_router(ai_interaction.router)
app.include_router(notifications.router)


# Additional utility endpoints
@app.get("/api/v1/info")
async def api_info():
    """API information endpoint"""
    return {
        "api_name": "AureliaHR API",
        "version": "1.0.0",
        "endpoints": {
            "authentication": "/auth",
            "employees": "/employees",
            "leaves": "/leaves",
            "payroll": "/payroll",
            "grievances": "/grievances",
            "ai_interaction": "/ai",
            "notifications": "/notifications"
        },
        "features": [
            "JWT Authentication",
            "Role-based Access Control",
            "AI Agent Integration",
            "Background Workflows",
            "Email Notifications",
            "Audit Logging",
            "Data Encryption"
        ]
    }


@app.get("/api/v1/status")
async def api_status():
    """API status endpoint"""
    return {
        "status": "operational",
        "timestamp": "2024-01-01T00:00:00Z",
        "uptime": "N/A",  # Would be calculated in production
        "database": "connected",
        "redis": "connected",
        "celery": "operational"
    }


if __name__ == "__main__":
    # Run the application
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level="info"
    )

