from fastapi import APIRouter, File, UploadFile, HTTPException
import face_recognition
import numpy as np
import io
from PIL import Image, ImageEnhance
from models.comparison import Comparison, ComparisonResponse
from models.hero import Hero
import base64

router = APIRouter(prefix="/api/compare", tags=["Face Comparison"])

# Global variables for loaded heroes
known_face_encodings = []
known_face_names = []
known_face_ids = []

def preprocess_image_for_detection(image_data: bytes):
    """Preprocess image to improve face detection"""
    try:
        # Load with PIL for preprocessing
        pil_image = Image.open(io.BytesIO(image_data))
        
        # Convert to RGB if needed
        if pil_image.mode != 'RGB':
            pil_image = pil_image.convert('RGB')
        
        # Enhance contrast
        enhancer = ImageEnhance.Contrast(pil_image)
        pil_image = enhancer.enhance(1.5)
        
        # Enhance brightness
        enhancer = ImageEnhance.Brightness(pil_image)
        pil_image = enhancer.enhance(1.2)
        
        # Convert to numpy array for face_recognition
        return np.array(pil_image)
    except Exception as e:
        print(f"Error preprocessing image: {e}")
        # Fallback to original loading
        return face_recognition.load_image_file(io.BytesIO(image_data))

def load_known_faces():
    """Load hero faces from database (face encodings only, not image data)."""
    global known_face_encodings, known_face_names, known_face_ids
    
    try:
        print("Loading heroes for face comparison...")
        heroes = Hero.get_all_heroes()  # This now only loads face encodings, not image data
        
        known_face_encodings.clear()
        known_face_names.clear()
        known_face_ids.clear()
        
        for hero in heroes:
            known_face_encodings.append(hero["face_encoding"])
            known_face_names.append(hero["name"])
            known_face_ids.append(hero["id"])
        
        print(f"✅ Loaded {len(heroes)} heroes for comparison:")
        for i, name in enumerate(known_face_names):
            print(f"   - ID {known_face_ids[i]}: {name}")
        
    except Exception as e:
        print(f"❌ Error loading heroes: {e}")
        raise e

@router.post("/", response_model=ComparisonResponse)
async def compare_faces(file: UploadFile = File(...)):
    """
    Compare uploaded face with heroes in database.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file selected")

    # Load heroes if not already loaded
    if not known_face_encodings:
        load_known_faces()
    
    if not known_face_encodings:
        raise HTTPException(status_code=500, detail="No hero data loaded. Please upload heroes first.")

    try:
        # Read image data
        image_data = await file.read()
        
        print("Attempting face detection...")
        
        # First try with original image
        print("Trying original image...")
        unknown_image = face_recognition.load_image_file(io.BytesIO(image_data))
        face_locations_original = face_recognition.face_locations(unknown_image, model="hog")
        print(f"Original image: {len(face_locations_original)} faces found")
        
        # If no faces found, try with enhanced image
        if len(face_locations_original) == 0:
            print("No faces in original, trying enhanced image...")
            unknown_image = preprocess_image_for_detection(image_data)
            face_locations_enhanced = face_recognition.face_locations(unknown_image, model="hog")
            print(f"Enhanced image: {len(face_locations_enhanced)} faces found")
            
            if len(face_locations_enhanced) > 0:
                unknown_face_encodings = face_recognition.face_encodings(unknown_image, face_locations_enhanced)
            else:
                # Last resort: try with upsampling
                print("Trying with upsampling...")
                face_locations_up = face_recognition.face_locations(unknown_image, number_of_times_to_upsample=2, model="hog")
                print(f"Upsampled: {len(face_locations_up)} faces found")
                if len(face_locations_up) > 0:
                    unknown_face_encodings = face_recognition.face_encodings(unknown_image, face_locations_up)
                else:
                    unknown_face_encodings = []
        else:
            # Use original image results
            unknown_face_encodings = face_recognition.face_encodings(unknown_image, face_locations_original)

        if len(unknown_face_encodings) == 0:
            print("❌ No face detected with any method.")
            
            # Save failed comparison
            comparison_id = Comparison.save_comparison(image_data, "no_face_found")
            
            # Convert user image to base64 for mobile app
            user_image_b64 = base64.b64encode(image_data).decode('utf-8')
            
            return {
                "result": "no_face_found",
                "message": "No face detected in photo. Try with clearer photo, good lighting, and face facing camera.",
                "comparison_id": comparison_id,
                "user_image": user_image_b64,
                "hero_image": None,
                "suggestions": [
                    "Ensure face is facing the camera",
                    "Use good lighting",
                    "Avoid shadows on face",
                    "Make sure face is clearly visible and not cropped"
                ],
                "timestamp": Comparison.get_current_timestamp()
            }

        unknown_face_encoding = unknown_face_encodings[0]
        
        # Compare with known faces
        face_distances = face_recognition.face_distance(known_face_encodings, unknown_face_encoding)
        best_match_index = int(face_distances.argmin())
        
        name = known_face_names[best_match_index]
        similarity_score = float((1 - face_distances[best_match_index]) * 100)
        similarity_score = round(similarity_score, 2)
        
        print(f"✅ Face detected successfully. Result: Most similar to {name}")

        # Get hero image data
        hero_id = known_face_ids[best_match_index]
        hero_image_data = Hero.get_hero_image(hero_id)
        
        # Convert images to base64 for mobile app
        user_image_b64 = base64.b64encode(image_data).decode('utf-8')
        hero_image_b64 = base64.b64encode(hero_image_data).decode('utf-8') if hero_image_data else None
        
        # Save successful comparison (convert numpy types to Python types)
        comparison_id = Comparison.save_comparison(
            image_data, "success", name, float(similarity_score)
        )

        return {
            "result": "success",
            "message": f"Face most similar to {name}",
            "match_name": name,
            "match_hero_id": hero_id,
            "similarity_score": similarity_score,
            "comparison_id": comparison_id,
            "user_image": user_image_b64,
            "hero_image": hero_image_b64,
            "timestamp": Comparison.get_current_timestamp()
        }

    except Exception as e:
        print(f"Error processing file: {e}")
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")

@router.get("/history")
async def get_comparison_history(limit: int = 50):
    """Get comparison history."""
    try:
        history = Comparison.get_comparison_history(limit)
        return {"history": history, "total": len(history)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get history: {str(e)}")

@router.get("/heroes-list")
async def get_heroes_for_mobile():
    """Get heroes list optimized for mobile apps."""
    try:
        # Get basic hero info first (without face encodings)
        heroes = Hero.get_heroes_basic_info()
        mobile_heroes = []
        
        for hero in heroes:
            # Get hero image separately (only when needed)
            hero_image_data = Hero.get_hero_image(hero["id"])
            hero_image_b64 = base64.b64encode(hero_image_data).decode('utf-8') if hero_image_data else None
            
            mobile_heroes.append({
                "id": hero["id"],
                "name": hero["name"],
                "image": hero_image_b64
            })
        
        return {
            "heroes": mobile_heroes,
            "total": len(mobile_heroes),
            "timestamp": Comparison.get_current_timestamp()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get heroes: {str(e)}")

@router.post("/reload-heroes")
async def reload_heroes():
    """Reload heroes from database."""
    try:
        load_known_faces()
        return {"message": f"Reloaded {len(known_face_names)} heroes", "heroes": known_face_names}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to reload heroes: {str(e)}")

@router.get("/mobile-status")
async def mobile_status():
    """Status endpoint optimized for mobile apps."""
    return {
        "status": "online",
        "heroes_loaded": len(known_face_names),
        "available_heroes": known_face_names,
        "api_version": "2.0.0",
        "features": {
            "face_detection": True,
            "image_enhancement": True,
            "base64_images": True,
            "comparison_history": True
        },
        "timestamp": Comparison.get_current_timestamp()
    }