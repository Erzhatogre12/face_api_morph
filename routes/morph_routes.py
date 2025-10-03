from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
import base64
from models.database import get_db_connection
from models.hero import Hero
import logging

router = APIRouter(prefix="/api/morph", tags=["Face Morphing"])

@router.get("/heroes")
async def get_heroes_for_morphing(
    include_images: bool = Query(True, description="Include base64 encoded images"),
    image_size: str = Query("medium", description="Image size: small, medium, large")
):
    """
    Get all heroes with their images for client-side face morphing.
    Returns high-quality images suitable for morphing operations.
    """
    try:
        # Use optimized method to get basic hero info
        heroes = Hero.get_heroes_basic_info()
        
        result = []
        for hero in heroes:
            hero_data = {
                "id": hero["id"],
                "name": hero["name"],
                "morphing_ready": True
            }
            
            if include_images:
                # Get image data separately only when needed
                image_data = Hero.get_hero_image(hero["id"])
                if image_data:
                    # Convert image to base64 for morphing
                    image_base64 = base64.b64encode(image_data).decode('utf-8')
                    hero_data["image"] = image_base64
                    hero_data["image_format"] = "base64"
                    hero_data["image_size"] = image_size
            
            result.append(hero_data)
        
        return {
            "heroes": result,
            "total": len(result),
            "morphing_info": {
                "client_side_morphing": True,
                "recommended_blend_ratio": 0.5,
                "supported_formats": ["jpg", "jpeg", "png"],
                "image_processing_tips": [
                    "Align faces before morphing",
                    "Use similar lighting conditions",
                    "Ensure both faces are front-facing",
                    "Apply gaussian blur for smooth blending"
                ]
            }
        }
        
    except Exception as e:
        logging.error(f"Error getting heroes for morphing: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get heroes: {str(e)}")

@router.get("/hero/{hero_id}")
async def get_hero_for_morphing(hero_id: int):
    """
    Get a specific hero with high-quality image for morphing.
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, name, image_data FROM heroes WHERE id = %s", (hero_id,))
        hero = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        if not hero:
            raise HTTPException(status_code=404, detail="Hero not found")
        
        result = {
            "id": hero[0],
            "name": hero[1],
            "morphing_ready": True
        }
        
        if hero[2]:
            # High-quality image for morphing
            image_base64 = base64.b64encode(hero[2]).decode('utf-8')
            result["image"] = image_base64
            result["image_format"] = "base64"
            result["morphing_metadata"] = {
                "recommended_blend_ratio": 0.5,
                "face_alignment_required": True,
                "preprocessing_steps": [
                    "Detect face landmarks",
                    "Align face orientation", 
                    "Normalize lighting",
                    "Resize to match user image"
                ]
            }
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error getting hero {hero_id} for morphing: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get hero: {str(e)}")

@router.get("/morphing-guide")
async def get_morphing_guide():
    """
    Get comprehensive guide for client-side face morphing.
    """
    return {
        "morphing_guide": {
            "overview": "Client-side face morphing with Indonesian heroes",
            "steps": [
                {
                    "step": 1,
                    "title": "Download Hero Images",
                    "description": "Get hero images from /api/morph/heroes endpoint",
                    "endpoint": "/api/morph/heroes?include_images=true"
                },
                {
                    "step": 2,
                    "title": "Capture User Photo",
                    "description": "Take or select user photo with clear face visibility",
                    "requirements": ["Front-facing", "Good lighting", "Single face"]
                },
                {
                    "step": 3,
                    "title": "Face Detection",
                    "description": "Detect face landmarks in both images",
                    "libraries": ["dlib", "mediapipe", "opencv"]
                },
                {
                    "step": 4,
                    "title": "Face Alignment",
                    "description": "Align faces based on eye and nose positions",
                    "key_points": ["Eyes", "Nose", "Mouth corners"]
                },
                {
                    "step": 5,
                    "title": "Morphing Process",
                    "description": "Blend faces using weighted average",
                    "blend_ratios": {
                        "subtle": 0.3,
                        "balanced": 0.5,
                        "strong": 0.7
                    }
                },
                {
                    "step": 6,
                    "title": "Post-processing",
                    "description": "Apply smoothing and color correction",
                    "techniques": ["Gaussian blur", "Color matching", "Edge smoothing"]
                }
            ],
            "recommended_libraries": {
                "flutter": [
                    "opencv_dart",
                    "image",
                    "ml_kit"
                ],
                "react_native": [
                    "react-native-opencv",
                    "react-native-vision-camera",
                    "react-native-image-manipulator"
                ]
            },
            "performance_tips": [
                "Resize images to 512x512 for processing",
                "Use GPU acceleration when available",
                "Cache processed hero images",
                "Implement progressive morphing for real-time preview"
            ]
        }
    }

@router.get("/blend-presets")
async def get_blend_presets():
    """
    Get predefined blending presets for different morphing effects.
    """
    return {
        "blend_presets": {
            "subtle_hero": {
                "user_weight": 0.7,
                "hero_weight": 0.3,
                "description": "Slight hero influence on user face",
                "use_case": "Gentle transformation"
            },
            "balanced_morph": {
                "user_weight": 0.5,
                "hero_weight": 0.5,
                "description": "Equal blend of user and hero",
                "use_case": "Classic face morphing"
            },
            "hero_dominant": {
                "user_weight": 0.3,
                "hero_weight": 0.7,
                "description": "Strong hero characteristics",
                "use_case": "Dramatic transformation"
            },
            "face_swap": {
                "user_weight": 0.1,
                "hero_weight": 0.9,
                "description": "Almost complete face replacement",
                "use_case": "Face swap effect"
            }
        },
        "morphing_parameters": {
            "face_regions": {
                "eyes": {"weight": 1.0, "blend_mode": "overlay"},
                "nose": {"weight": 0.8, "blend_mode": "normal"},
                "mouth": {"weight": 0.9, "blend_mode": "normal"},
                "jawline": {"weight": 0.6, "blend_mode": "soft_light"},
                "forehead": {"weight": 0.7, "blend_mode": "normal"}
            },
            "smoothing": {
                "gaussian_blur_radius": 2,
                "edge_feathering": 5,
                "color_matching": True
            }
        }
    }