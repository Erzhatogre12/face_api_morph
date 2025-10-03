from pydantic import BaseModel
from typing import Optional, List
import psycopg2
from datetime import datetime
from .database import get_db_connection

class ComparisonResponse(BaseModel):
    result: str
    message: str
    match_name: Optional[str] = None
    match_hero_id: Optional[int] = None
    similarity_score: Optional[float] = None
    comparison_id: Optional[int] = None
    user_image: Optional[str] = None  # base64 encoded user image
    hero_image: Optional[str] = None  # base64 encoded hero image
    timestamp: Optional[str] = None
    suggestions: Optional[List[str]] = None

class ComparisonHistory(BaseModel):
    id: int
    user_image_data: str  # base64 encoded
    match_name: Optional[str]
    similarity_score: Optional[float]
    result: str
    created_at: datetime

class Comparison:
    @staticmethod
    def save_comparison(image_data: bytes, result: str, match_name: str = None, 
                       similarity_score: float = None) -> int:
        """Save comparison result to database."""
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            
            # Convert numpy types to Python types for PostgreSQL compatibility
            score = float(similarity_score) if similarity_score is not None else None
            
            cur.execute("""
                INSERT INTO user_comparisons (user_image_data, result, match_name, similarity_score, created_at) 
                VALUES (%s, %s, %s, %s, %s) RETURNING id;
            """, (psycopg2.Binary(image_data), result, match_name, score, datetime.now()))
            
            comparison_id = cur.fetchone()[0]
            conn.commit()
            cur.close()
            conn.close()
            
            return comparison_id
            
        except Exception as e:
            raise Exception(f"Failed to save comparison: {str(e)}")
    
    @staticmethod
    def get_comparison_history(limit: int = 50) -> List[dict]:
        """Get comparison history."""
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT id, user_image_data, result, match_name, similarity_score, created_at 
                FROM user_comparisons 
                ORDER BY created_at DESC 
                LIMIT %s;
            """, (limit,))
            
            rows = cur.fetchall()
            history = []
            
            for row in rows:
                comparison_id, image_data, result, match_name, similarity_score, created_at = row
                # Convert image data to base64 for JSON response
                import base64
                image_b64 = base64.b64encode(image_data).decode('utf-8') if image_data else None
                
                history.append({
                    "id": comparison_id,
                    "user_image_data": image_b64,
                    "result": result,
                    "match_name": match_name,
                    "similarity_score": similarity_score,
                    "created_at": created_at
                })
            
            cur.close()
            conn.close()
            return history
            
        except Exception as e:
            raise Exception(f"Failed to get comparison history: {str(e)}")
    
    @staticmethod
    def get_current_timestamp() -> str:
        """Get current timestamp in ISO format for mobile apps."""
        return datetime.now().isoformat()