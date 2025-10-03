#!/usr/bin/env python3
"""
Migration script to move existing hero photos from photos/ folder to database
"""
import os
import face_recognition
from models.hero import Hero
from models.database import get_db_connection
import psycopg2

def migrate_photos_to_database():
    """Migrate photos from photos/ folder to database."""
    photos_dir = "photos"
    
    if not os.path.exists(photos_dir):
        print("❌ Photos directory not found!")
        return
    
    # Hero name mapping from filenames
    hero_mapping = {
        "dewi_sartika.jpeg": "Dewi Sartika",
        "kapten_muslihat.jpeg": "Kapten Muslihat", 
        "mayor_oking.jpeg": "Mayor Oking",
        "ra_kartini.jpeg": "RA Kartini"
    }
    
    print("🔄 Starting photo migration to database...")
    
    for filename, hero_name in hero_mapping.items():
        photo_path = os.path.join(photos_dir, filename)
        
        if not os.path.exists(photo_path):
            print(f"⚠️  Photo not found: {photo_path}")
            continue
            
        try:
            print(f"📸 Processing {hero_name}...")
            
            # Read image data
            with open(photo_path, 'rb') as f:
                image_data = f.read()
            
            # Process for face recognition
            image = face_recognition.load_image_file(photo_path)
            face_encodings = face_recognition.face_encodings(image)
            
            if len(face_encodings) == 0:
                print(f"❌ No face detected in {filename}")
                continue
            
            face_encoding = face_encodings[0]
            
            # Check if hero already exists
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("SELECT id FROM heroes WHERE name = %s;", (hero_name,))
            existing = cur.fetchone()
            
            if existing:
                hero_id = existing[0]
                print(f"⚠️  Hero {hero_name} already exists (ID: {hero_id})")
                
                # Check if it has image data
                cur.execute("SELECT image_data FROM heroes WHERE id = %s;", (hero_id,))
                image_result = cur.fetchone()
                
                if image_result[0] is None:
                    print(f"   Updating image data for {hero_name}...")
                    # Update with image data
                    cur.execute("UPDATE heroes SET image_data = %s WHERE id = %s;", 
                              (psycopg2.Binary(image_data), hero_id))
                    conn.commit()
                    print(f"   ✅ Updated {hero_name} with image data ({len(image_data)} bytes)")
                else:
                    print(f"   Already has image data, skipping...")
                
                cur.close()
                conn.close()
                continue
            
            # Save to database
            result = Hero.create_hero(hero_name, face_encoding, image_data)
            print(f"✅ {hero_name} migrated successfully (ID: {result['id']})")
            print(f"   Image size: {len(image_data)} bytes")
            
            cur.close()
            conn.close()
            
        except Exception as e:
            print(f"❌ Error processing {hero_name}: {e}")
    
    print("\n🎉 Migration completed!")
    
    # Show summary
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM heroes;")
        count = cur.fetchone()[0]
        print(f"📊 Total heroes in database: {count}")
        
        cur.execute("SELECT name FROM heroes ORDER BY name;")
        heroes = [row[0] for row in cur.fetchall()]
        print(f"👥 Heroes: {', '.join(heroes)}")
        
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error getting summary: {e}")

if __name__ == "__main__":
    print("🚀 Hero Photo Migration Tool")
    print("This will migrate photos from photos/ folder to the database.")
    
    response = input("Continue? (y/N): ").lower().strip()
    if response == 'y':
        migrate_photos_to_database()
    else:
        print("Migration cancelled.")