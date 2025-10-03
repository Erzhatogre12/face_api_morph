# Face Morph API - Indonesian Heroes Face Recognition & Morphing

🚀 **Complete API for face comparison and morphing with Indonesian heroes**

## 📋 Features

- **Face Recognition** - Compare user faces with Indonesian heroes
- **Face Morphing** - Client-side face blending with heroes
- **Mobile Ready** - Optimized for Flutter/React Native apps
- **High Performance** - Fast face detection and processing
- **Docker Support** - Easy deployment with containers
- **PostgreSQL Database** - Reliable data storage

## 🛠️ VPS Server Deployment Guide

### Prerequisites

- Ubuntu 20.04+ VPS server
- At least 2GB RAM
- 20GB storage space
- Root or sudo access

### Method 1: Docker Deployment (Recommended)

#### 1. **Server Setup**
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Add user to docker group
sudo usermod -aG docker $USER
newgrp docker
```

#### 2. **Clone Repository**
```bash
# Clone your project
git clone <your-repository-url>
cd face-morph-api

# Or upload files via SCP
scp -r ./face-morph-api user@your-vps-ip:/home/user/
```

#### 3. **Environment Configuration**
```bash
# Copy environment template
cp .env.example .env

# Edit environment variables
nano .env
```

**Configure `.env` file:**
```env
# Database Configuration
DB_HOST=db
DB_NAME=face_morph_db
DB_USER=face_morph_user
DB_PASS=your_secure_password_here

# Server Configuration
HOST=0.0.0.0
PORT=8000

# Security (Change in production)
SECRET_KEY=your_secret_key_here

# PostgreSQL Configuration
POSTGRES_DB=face_morph_db
POSTGRES_USER=face_morph_user
POSTGRES_PASSWORD=your_secure_password_here
```

#### 4. **Deploy with Docker**
```bash
# Build and start services
docker-compose up -d

# Check if services are running
docker-compose ps

# View logs
docker-compose logs -f api
```

#### 5. **Setup Database**
```bash
# Wait for database to be ready (30 seconds)
sleep 30

# Setup database schema
docker-compose exec api python setup_database.py

# Migrate hero photos to database
docker-compose exec api python migrate_photos_to_db.py
```

#### 6. **Configure Firewall**
```bash
# Allow HTTP and HTTPS
sudo ufw allow 80
sudo ufw allow 443
sudo ufw allow 8000

# Enable firewall
sudo ufw enable
```

### Method 2: Manual Installation

#### 1. **Install Dependencies**
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and PostgreSQL
sudo apt install python3 python3-pip python3-venv postgresql postgresql-contrib nginx -y

# Install system dependencies for face recognition
sudo apt install build-essential cmake libopenblas-dev liblapack-dev -y
sudo apt install libx11-dev libgtk-3-dev libboost-python-dev -y
```

#### 2. **Setup PostgreSQL**
```bash
# Start PostgreSQL
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Create database and user
sudo -u postgres psql << EOF
CREATE DATABASE face_morph_db;
CREATE USER face_morph_user WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE face_morph_db TO face_morph_user;
\q
EOF
```

#### 3. **Setup Application**
```bash
# Create app directory
sudo mkdir -p /opt/face-morph-api
cd /opt/face-morph-api

# Clone or upload your code
git clone <your-repository-url> .

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt
```

#### 4. **Configure Environment**
```bash
# Create environment file
cp .env.example .env
nano .env
```

**Update `.env` for manual installation:**
```env
DB_HOST=localhost
DB_NAME=face_morph_db
DB_USER=face_morph_user
DB_PASS=your_secure_password_here
HOST=0.0.0.0
PORT=8000
```

#### 5. **Setup Database Schema**
```bash
# Activate virtual environment
source venv/bin/activate

# Setup database
python setup_database.py

# Migrate photos
python migrate_photos_to_db.py
```

#### 6. **Create Systemd Service**
```bash
# Create service file
sudo nano /etc/systemd/system/face-morph-api.service
```

**Service configuration:**
```ini
[Unit]
Description=Face Morph API
After=network.target postgresql.service

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/face-morph-api
Environment=PATH=/opt/face-morph-api/venv/bin
ExecStart=/opt/face-morph-api/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

```bash
# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable face-morph-api
sudo systemctl start face-morph-api

# Check status
sudo systemctl status face-morph-api
```

### Method 3: Nginx Reverse Proxy (Production)

#### 1. **Configure Nginx**
```bash
# Create Nginx configuration
sudo nano /etc/nginx/sites-available/face-morph-api
```

**Nginx configuration:**
```nginx
server {
    listen 80;
    server_name your-domain.com;  # Replace with your domain

    client_max_body_size 10M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # CORS headers
        add_header Access-Control-Allow-Origin *;
        add_header Access-Control-Allow-Methods "GET, POST, PUT, DELETE, OPTIONS";
        add_header Access-Control-Allow-Headers "DNT,User-Agent,X-Requested-With,If-Modified-Since,Cache-Control,Content-Type,Range";
        
        # Handle preflight requests
        if ($request_method = 'OPTIONS') {
            add_header Access-Control-Allow-Origin *;
            add_header Access-Control-Allow-Methods "GET, POST, PUT, DELETE, OPTIONS";
            add_header Access-Control-Allow-Headers "DNT,User-Agent,X-Requested-With,If-Modified-Since,Cache-Control,Content-Type,Range";
            add_header Access-Control-Max-Age 1728000;
            add_header Content-Type 'text/plain; charset=utf-8';
            add_header Content-Length 0;
            return 204;
        }
    }
}
```

#### 2. **Enable Nginx Site**
```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/face-morph-api /etc/nginx/sites-enabled/

# Test configuration
sudo nginx -t

# Restart Nginx
sudo systemctl restart nginx
```

#### 3. **SSL Certificate (Optional)**
```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx -y

# Get SSL certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

## 🔧 Server Management

### **Check Service Status**
```bash
# Docker deployment
docker-compose ps
docker-compose logs api

# Manual deployment
sudo systemctl status face-morph-api
sudo journalctl -u face-morph-api -f
```

### **Update Application**
```bash
# Docker deployment
git pull
docker-compose down
docker-compose up -d --build

# Manual deployment
cd /opt/face-morph-api
git pull
sudo systemctl restart face-morph-api
```

### **Database Backup**
```bash
# Docker deployment
docker-compose exec db pg_dump -U face_morph_user face_morph_db > backup.sql

# Manual deployment
pg_dump -U face_morph_user -h localhost face_morph_db > backup.sql
```

### **Monitor Resources**
```bash
# Check disk usage
df -h

# Check memory usage
free -h

# Check CPU usage
htop

# Check Docker containers
docker stats
```

## 🌐 API Endpoints

Once deployed, your API will be available at:

- **API Documentation**: `http://your-server-ip:8000/api/docs`
- **Health Check**: `http://your-server-ip:8000/api/health`
- **Face Comparison**: `POST http://your-server-ip:8000/api/compare/`
- **Heroes List**: `GET http://your-server-ip:8000/api/heroes/`
- **Hero Image**: `GET http://your-server-ip:8000/api/heroes/{id}/image`
- **Heroes for Mobile**: `GET http://your-server-ip:8000/api/compare/heroes-list`
- **Heroes for Morphing**: `GET http://your-server-ip:8000/api/morph/heroes`
- **Mobile Status**: `GET http://your-server-ip:8000/api/compare/mobile-status`

### **Face Comparison Response Example:**
```json
{
  "result": "success",
  "message": "Face most similar to RA Kartini",
  "match_name": "RA Kartini",
  "match_hero_id": 1,
  "similarity_score": 85.67,
  "comparison_id": 123,
  "user_image": "base64_encoded_user_image",
  "hero_image": "base64_encoded_hero_image",
  "timestamp": "2024-10-03T16:30:45.123456"
}
```

### **Heroes List Response Example:**
```json
{
  "heroes": [
    {
      "id": 1,
      "name": "RA Kartini",
      "image": "base64_encoded_hero_image"
    }
  ],
  "total": 4,
  "timestamp": "2024-10-03T16:30:45.123456"
}
```

## 📱 Mobile App Integration

Your Flutter/React Native app should connect to:
```
Base URL: http://your-server-ip:8000
# Or with domain: https://your-domain.com
```

See `FLUTTER_INTEGRATION.md` for complete mobile integration guide.

## 🔒 Security Recommendations

### **Production Security**
```bash
# Update CORS origins in main.py
allow_origins=["https://your-app-domain.com"]

# Use strong passwords
# Enable firewall
sudo ufw enable

# Regular updates
sudo apt update && sudo apt upgrade -y
```

### **Environment Variables**
```env
# Use strong passwords
DB_PASS=very_secure_random_password_here
SECRET_KEY=random_secret_key_for_jwt_tokens

# Restrict CORS in production
ALLOWED_ORIGINS=https://your-app-domain.com
```

## 🚨 Troubleshooting

### **Common Issues**

1. **Port 8000 already in use**
```bash
sudo lsof -i :8000
sudo kill -9 <PID>
```

2. **Database connection failed**
```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Check database exists
sudo -u postgres psql -l
```

3. **Face recognition library issues**
```bash
# Install additional dependencies
sudo apt install libopenblas-dev liblapack-dev
pip install --upgrade dlib face-recognition
```

4. **Memory issues**
```bash
# Add swap space
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

### **Logs Location**
```bash
# Docker logs
docker-compose logs api

# Systemd logs
sudo journalctl -u face-morph-api -f

# Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

## 📊 Performance Optimization

### **For High Traffic**
```bash
# Increase worker processes in docker-compose.yml
command: uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4

# Or in systemd service
ExecStart=/opt/face-morph-api/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### **Database Optimization**
```sql
-- Connect to PostgreSQL
sudo -u postgres psql face_morph_db

-- Create indexes for better performance
CREATE INDEX idx_heroes_name ON heroes(name);
CREATE INDEX idx_comparisons_timestamp ON comparisons(timestamp);
```

## 🧪 Testing Your Deployment

### **Test API Endpoints**
```bash
# Test health endpoint
curl http://your-server-ip:8000/api/health

# Test heroes list
curl http://your-server-ip:8000/api/heroes/

# Test specific hero image
curl http://your-server-ip:8000/api/heroes/1/image -o hero_1.jpg
```

### **Manual API Testing**
```bash
# Test health endpoint
curl http://your-server-ip:8000/api/health

# Test heroes list
curl http://your-server-ip:8000/api/heroes/

# Test specific hero image
curl http://your-server-ip:8000/api/heroes/1/image -o hero_1.jpg

# Test heroes with image info
curl http://your-server-ip:8000/api/heroes/list-with-images

# Test mobile heroes list
curl http://your-server-ip:8000/api/compare/heroes-list

# Test morphing heroes
curl http://your-server-ip:8000/api/morph/heroes?include_images=true

# Test face comparison (with image file)
curl -X POST -F "file=@test_photo.jpg" http://your-server-ip:8000/api/compare/
```

### **Expected Response Features**
✅ **Hero ID included** - `match_hero_id` field in comparison response  
✅ **Base64 Images** - Both user and hero images returned as base64  
✅ **Mobile Optimized** - All endpoints return mobile-friendly JSON  
✅ **Timestamps** - ISO format timestamps for mobile apps  

## 🎉 Success!

Your Face Morph API is now running on your VPS server! 

- **API Docs**: `http://your-server-ip:8000/api/docs`
- **Health Check**: `http://your-server-ip:8000/api/health`
- **Mobile Ready**: Ready for Flutter/React Native integration

For mobile app development, check `FLUTTER_INTEGRATION.md` for complete integration guide.

---

**Need help?** Check the troubleshooting section or review the logs for any issues.