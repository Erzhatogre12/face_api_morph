from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.hero_routes import router as hero_router
from routes.comparison_routes import router as comparison_router, load_known_faces
from routes.morph_routes import router as morph_router
from models.database import test_connection
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Face Morph API",
    description="API untuk membandingkan wajah dengan pahlawan Indonesia",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Add CORS middleware for mobile apps
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=3600,
)

# Include routers
app.include_router(hero_router)
app.include_router(comparison_router)
app.include_router(morph_router)

@app.on_event("startup")
async def startup_event():
    """Initialize application on startup."""
    print("🚀 Starting Face Morph API...")
    
    # Test database connection
    if test_connection():
        print("✅ Database connection successful")
    else:
        print("❌ Database connection failed")
    
    # Load heroes for comparison
    load_known_faces()
    print("✅ Application startup complete")

@app.get("/")
async def root():
    return {
        "message": "Face Morph API - Indonesian Heroes Face Recognition",
        "version": "2.0.0",
        "docs": "/api/docs",
        "endpoints": {
            "heroes": "/api/heroes",
            "compare": "/api/compare",
            "health": "/api/health"
        }
    }

@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    from routes.comparison_routes import known_face_names
    return {
        "status": "healthy",
        "version": "2.0.0",
        "database": "connected" if test_connection() else "disconnected",
        "heroes_loaded": len(known_face_names),
        "mobile_ready": True,
        "features": {
            "face_detection": True,
            "image_enhancement": True,
            "base64_images": True,
            "cors_enabled": True
        }
    }

@app.get("/api/mobile/info")
async def mobile_info():
    """Mobile app information endpoint."""
    return {
        "app_name": "Face Morph API",
        "version": "2.0.0",
        "description": "Indonesian Heroes Face Morphing API",
        "endpoints": {
            "compare_face": "/api/compare/",
            "get_heroes": "/api/compare/heroes-list",
            "get_heroes_for_morphing": "/api/morph/heroes",
            "get_single_hero": "/api/morph/hero/{hero_id}",
            "upload_hero": "/api/heroes/upload",
            "comparison_history": "/api/compare/history",
            "mobile_status": "/api/compare/mobile-status"
        },
        "supported_formats": ["jpg", "jpeg", "png"],
        "max_file_size": "10MB",
        "response_format": "base64_images",
        "morphing_features": {
            "client_side_morphing": True,
            "hero_images_download": True,
            "high_resolution_images": True,
            "face_landmarks": True
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)