from fastapi import APIRouter, File, UploadFile, Form, HTTPException
from fastapi.responses import Response
import face_recognition
import io
from models.hero import Hero, HeroResponse

router = APIRouter(prefix="/api/heroes", tags=["Heroes"])

@router.post("/upload", response_model=HeroResponse)
async def upload_hero(
    file: UploadFile = File(...),
    name: str = Form(...)
):
    """
    Upload a new hero face to the database.
    Image is stored as binary data in PostgreSQL.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file selected")

    try:
        # Read image data
        image_data = await file.read()
        
        # Process image for face recognition
        image = face_recognition.load_image_file(io.BytesIO(image_data))
        face_encodings = face_recognition.face_encodings(image)
        
        if len(face_encodings) == 0:
            raise HTTPException(status_code=400, detail="No face detected in the image")
        
        face_encoding = face_encodings[0]
        
        # Save to database
        result = Hero.create_hero(name, face_encoding, image_data)
        
        return HeroResponse(**result)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to upload hero: {str(e)}")

@router.get("/")
async def get_heroes():
    """Get list of all heroes (without face encodings or image data)."""
    try:
        # Use optimized method that doesn't load face encodings or image data
        heroes = Hero.get_heroes_basic_info()
        hero_list = []
        
        for h in heroes:
            hero_info = {
                "id": h["id"], 
                "name": h["name"],
                "image_url": f"/api/heroes/{h['id']}/image"
            }
            hero_list.append(hero_info)
        
        return {
            "heroes": hero_list,
            "total": len(hero_list),
            "message": f"Found {len(hero_list)} heroes"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get heroes: {str(e)}")

@router.get("/list-with-images")
async def get_heroes_with_image_info():
    """Get list of all heroes with image availability info."""
    try:
        # Use the new method that gets image info directly from database
        hero_list = Hero.list_all_heroes_info()
        
        # Add image URLs
        for hero in hero_list:
            if hero["has_image"]:
                hero["image_url"] = f"/api/heroes/{hero['id']}/image"
            else:
                hero["image_url"] = None
        
        return {
            "heroes": hero_list,
            "total": len(hero_list),
            "heroes_with_images": sum(1 for h in hero_list if h["has_image"])
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get heroes with image info: {str(e)}")

@router.get("/debug/{hero_id}")
async def debug_hero(hero_id: int):
    """Debug endpoint to check hero data."""
    try:
        # Get hero with all data
        hero_data = Hero.get_hero_with_encoding(hero_id)
        
        if not hero_data:
            return {"error": f"Hero {hero_id} not found"}
        
        return {
            "id": hero_data["id"],
            "name": hero_data["name"],
            "has_face_encoding": hero_data["face_encoding"] is not None,
            "face_encoding_shape": hero_data["face_encoding"].shape if hero_data["face_encoding"] is not None else None,
            "has_image_data": hero_data["image_data"] is not None,
            "image_size": len(hero_data["image_data"]) if hero_data["image_data"] else 0,
            "image_url": f"/api/heroes/{hero_id}/image" if hero_data["image_data"] else None
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Debug error: {str(e)}")

@router.get("/{hero_id}/image")
async def get_hero_image(hero_id: int):
    """Get hero image by ID."""
    try:
        image_data = Hero.get_hero_image(hero_id)
        if not image_data:
            raise HTTPException(status_code=404, detail="Hero image not found")
        
        return Response(content=image_data, media_type="image/jpeg")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get hero image: {str(e)}")