-- Face Morph API Database Schema
-- PostgreSQL commands to create the required tables

-- Create heroes table with image data stored as binary
CREATE TABLE IF NOT EXISTS heroes (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    face_encoding BYTEA NOT NULL,
    image_data BYTEA NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create user_comparisons table to store comparison history
CREATE TABLE IF NOT EXISTS user_comparisons (
    id SERIAL PRIMARY KEY,
    user_image_data BYTEA NOT NULL,
    result VARCHAR(50) NOT NULL,
    match_name VARCHAR(255),
    similarity_score DECIMAL(5,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_heroes_name ON heroes(name);
CREATE INDEX IF NOT EXISTS idx_comparisons_created_at ON user_comparisons(created_at);
CREATE INDEX IF NOT EXISTS idx_comparisons_result ON user_comparisons(result);
CREATE INDEX IF NOT EXISTS idx_comparisons_match_name ON user_comparisons(match_name);

-- Create function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create trigger for heroes table
DROP TRIGGER IF EXISTS update_heroes_updated_at ON heroes;
CREATE TRIGGER update_heroes_updated_at
    BEFORE UPDATE ON heroes
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Optional: Create view for hero statistics
CREATE OR REPLACE VIEW hero_stats AS
SELECT 
    h.id,
    h.name,
    COALESCE(h.created_at, CURRENT_TIMESTAMP) as created_at,
    COUNT(uc.id) as total_matches,
    AVG(uc.similarity_score) as avg_similarity_score,
    MAX(uc.similarity_score) as max_similarity_score
FROM heroes h
LEFT JOIN user_comparisons uc ON h.name = uc.match_name
GROUP BY h.id, h.name, h.created_at
ORDER BY total_matches DESC;

-- Insert sample data (optional - remove if you don't want sample data)
-- You can uncomment these lines if you want to insert your existing heroes

/*
-- Example: Insert heroes from your photos folder
-- Note: You'll need to convert your existing photos to binary data
-- This is just an example structure

INSERT INTO heroes (name, face_encoding, image_data) VALUES 
('Dewi Sartika', decode('sample_encoding_data', 'base64'), decode('sample_image_data', 'base64')),
('RA Kartini', decode('sample_encoding_data', 'base64'), decode('sample_image_data', 'base64')),
('Kapten Muslihat', decode('sample_encoding_data', 'base64'), decode('sample_image_data', 'base64')),
('Mayor Oking', decode('sample_encoding_data', 'base64'), decode('sample_image_data', 'base64'));
*/

-- Grant permissions (adjust as needed for your setup)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO your_app_user;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO your_app_user;