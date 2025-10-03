from pydantic import BaseModel
from typing import Optional, List
import psycopg2
import pickle
import base64
from .database import get_db_connection

class HeroResponse(BaseModel):
    id: Optional[int] = None
    name: str
    message: str

class HeroCreate(BaseModel):
    name: str

class Hero:
    @staticmethod
    def create_hero(name: str, face_encoding: bytes, image_data: bytes) -> dict:
        """Create new hero in database with image stored as binary data."""
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            
            # Store face encoding and image as binary data
            encoding_bytes = pickle.dumps(face_encoding)
            
            cur.execute("""
                INSERT INTO heroes (name, face_encoding, image_data) 
                VALUES (%s, %s, %s) RETURNING id;
            """, (name, psycopg2.Binary(encoding_bytes), psycopg2.Binary(image_data)))
            
            hero_id = cur.fetchone()[0]
            conn.commit()
            cur.close()
            conn.close()
            
            return {"id": hero_id, "name": name, "message": f"Hero {name} created successfully"}
            
        except Exception as e:
            raise Exception(f"Failed to create hero: {str(e)}")
    
    @staticmethod
    def get_all_heroes() -> List[dict]:
        """Get all heroes with their face encodings (without image data for performance)."""
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            # Only select face_encoding, not image_data for better performance
            cur.execute("SELECT id, name, face_encoding FROM heroes ORDER BY id;")
            
            rows = cur.fetchall()
            heroes = []
            
            for hero_id, name, encoding_bytes in rows:
                if encoding_bytes:
                    try:
                        face_encoding = pickle.loads(encoding_bytes)
                        heroes.append({
                            "id": hero_id,
                            "name": name,
                            "face_encoding": face_encoding
                        })
                    except Exception as e:
                        print(f"Warning: Failed to load face encoding for hero {hero_id} ({name}): {e}")
                        continue
                else:
                    print(f"Warning: No face encoding for hero {hero_id} ({name})")
            
            cur.close()
            conn.close()
            print(f"Loaded {len(heroes)} heroes with face encodings")
            return heroes
            
        except Exception as e:
            raise Exception(f"Failed to get heroes: {str(e)}")
    
    @staticmethod
    def get_hero_image(hero_id: int) -> Optional[bytes]:
        """Get hero image data by ID."""
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            
            # First check if hero exists
            cur.execute("SELECT id, name FROM heroes WHERE id = %s;", (hero_id,))
            hero_info = cur.fetchone()
            
            if not hero_info:
                cur.close()
                conn.close()
                print(f"Hero with ID {hero_id} not found in database")
                return None
            
            print(f"Found hero: ID {hero_info[0]}, Name: {hero_info[1]}")
            
            # Get image data
            cur.execute("SELECT image_data FROM heroes WHERE id = %s;", (hero_id,))
            result = cur.fetchone()
            
            cur.close()
            conn.close()
            
            if result and result[0]:
                print(f"Image data found for hero {hero_id}: {len(result[0])} bytes")
                return result[0]
            else:
                print(f"No image data found for hero {hero_id}")
                return None
            
        except Exception as e:
            print(f"Database error getting hero image {hero_id}: {str(e)}")
            raise Exception(f"Failed to get hero image: {str(e)}")
    
    @staticmethod
    def get_hero_with_encoding(hero_id: int) -> Optional[dict]:
        """Get hero with face encoding by ID."""
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("SELECT id, name, face_encoding, image_data FROM heroes WHERE id = %s;", (hero_id,))
            
            result = cur.fetchone()
            cur.close()
            conn.close()
            
            if result:
                hero_id, name, encoding_bytes, image_data = result
                face_encoding = pickle.loads(encoding_bytes)
                return {
                    "id": hero_id,
                    "name": name,
                    "face_encoding": face_encoding,
                    "image_data": image_data
                }
            return None
            
        except Exception as e:
            raise Exception(f"Failed to get hero with encoding: {str(e)}")
    
    @staticmethod
    def get_heroes_basic_info() -> List[dict]:
        """Get basic hero info without face encodings or image data."""
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("SELECT id, name FROM heroes ORDER BY id;")
            
            rows = cur.fetchall()
            heroes = []
            
            for hero_id, name in rows:
                heroes.append({
                    "id": hero_id,
                    "name": name
                })
            
            cur.close()
            conn.close()
            return heroes
            
        except Exception as e:
            raise Exception(f"Failed to get heroes basic info: {str(e)}")
    
    @staticmethod
    def list_all_heroes_info() -> List[dict]:
        """Get basic info about all heroes including image availability."""
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT id, name, 
                       CASE WHEN image_data IS NOT NULL THEN true ELSE false END as has_image,
                       CASE WHEN image_data IS NOT NULL THEN octet_length(image_data) ELSE 0 END as image_size,
                       CASE WHEN face_encoding IS NOT NULL THEN true ELSE false END as has_encoding,
                       created_at
                FROM heroes 
                ORDER BY id;
            """)
            
            rows = cur.fetchall()
            heroes = []
            
            for row in rows:
                hero_id, name, has_image, image_size, has_encoding, created_at = row
                heroes.append({
                    "id": hero_id,
                    "name": name,
                    "has_image": has_image,
                    "image_size": image_size,
                    "has_encoding": has_encoding,
                    "created_at": created_at
                })
            
            cur.close()
            conn.close()
            return heroes
            
        except Exception as e:
            raise Exception(f"Failed to list heroes info: {str(e)}")