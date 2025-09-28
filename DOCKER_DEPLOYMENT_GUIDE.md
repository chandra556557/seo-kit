# Docker Deployment Guide for SEO AI Application

This guide provides instructions for deploying the SEO AI application using Docker and Docker Compose on Ubuntu.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Docker Installation](#docker-installation)
3. [Application Setup](#application-setup)
4. [Docker Configuration](#docker-configuration)
5. [Deployment](#deployment)
6. [SSL/HTTPS with Docker](#ssl-https-with-docker)
7. [Monitoring & Maintenance](#monitoring--maintenance)
8. [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements
- Ubuntu 20.04 LTS or later
- Minimum 4GB RAM (8GB recommended for production)
- 30GB free disk space
- Root or sudo access
- Domain name (for production with SSL)

## Docker Installation

### 1. Install Docker
```bash
# Update package index
sudo apt update

# Install required packages
sudo apt install -y apt-transport-https ca-certificates curl gnupg lsb-release

# Add Docker's official GPG key
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# Add Docker repository
echo "deb [arch=amd64 signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Update package index again
sudo apt update

# Install Docker Engine
sudo apt install -y docker-ce docker-ce-cli containerd.io

# Start and enable Docker
sudo systemctl start docker
sudo systemctl enable docker

# Add current user to docker group
sudo usermod -aG docker $USER

# Log out and back in, or run:
newgrp docker

# Verify Docker installation
docker --version
```

### 2. Install Docker Compose
```bash
# Download Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose

# Make it executable
sudo chmod +x /usr/local/bin/docker-compose

# Verify installation
docker-compose --version
```

## Application Setup

### 1. Prepare Application Directory
```bash
# Create application directory
sudo mkdir -p /opt/seo-ai-app
sudo chown $USER:$USER /opt/seo-ai-app
cd /opt/seo-ai-app

# Clone repository (replace with your repo URL)
git clone https://github.com/your-username/seo-ai-app.git .

# Or upload your application files
```

### 2. Create Environment Files
```bash
# Create backend environment file
cp backend/.env.example backend/.env
nano backend/.env
```

#### Backend Environment Configuration
```bash
# Database Configuration
DATABASE_TYPE=postgresql
DATABASE_URL=postgresql://seo_ai_user:seo_ai_secure_password_2024@postgres:5432/seo_ai_db

# Flask Configuration
FLASK_ENV=production
FLASK_DEBUG=False
SECRET_KEY=your_very_secure_secret_key_here_change_this

# API Keys (add your actual keys)
OPENAI_API_KEY=your_openai_api_key
GOOGLE_API_KEY=your_google_api_key
SEMRUSH_API_KEY=your_semrush_api_key

# Server Configuration
HOST=0.0.0.0
PORT=5000
```

## Docker Configuration

### 1. Create Dockerfile for Backend
```bash
# Create Dockerfile for backend
nano backend/Dockerfile
```

#### Backend Dockerfile Content
```dockerfile
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# Start application
CMD ["python", "app.py"]
```

### 2. Create Dockerfile for Frontend
```bash
# Create Dockerfile for frontend
nano Dockerfile
```

#### Frontend Dockerfile Content
```dockerfile
# Build stage
FROM node:18-alpine as build

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm ci --only=production

# Copy source code
COPY . .

# Build application
RUN npm run build

# Production stage
FROM nginx:alpine

# Copy built files
COPY --from=build /app/dist /usr/share/nginx/html

# Copy nginx configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Expose port
EXPOSE 80

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD curl -f http://localhost/ || exit 1

# Start nginx
CMD ["nginx", "-g", "daemon off;"]
```

### 3. Create Nginx Configuration
```bash
# Create nginx configuration
nano nginx.conf
```

#### Nginx Configuration Content
```nginx
server {
    listen 80;
    server_name localhost;
    
    root /usr/share/nginx/html;
    index index.html;
    
    # Gzip compression
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css text/xml text/javascript application/javascript application/xml+rss application/json;
    
    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header X-Content-Type-Options "nosniff" always;
    
    # Handle React Router
    location / {
        try_files $uri $uri/ /index.html;
    }
    
    # API proxy to backend
    location /api/ {
        proxy_pass http://backend:5000/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
        proxy_read_timeout 300s;
        proxy_connect_timeout 75s;
    }
    
    # Static assets caching
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

### 4. Update Docker Compose Configuration
```bash
# Update the existing docker-compose.yml
nano docker-compose.yml
```

#### Enhanced Docker Compose Configuration
```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    container_name: seo_ai_postgres
    restart: unless-stopped
    environment:
      POSTGRES_DB: seo_ai_db
      POSTGRES_USER: seo_ai_user
      POSTGRES_PASSWORD: seo_ai_secure_password_2024
      POSTGRES_INITDB_ARGS: "--encoding=UTF8 --locale=C"
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./backend/sql/init:/docker-entrypoint-initdb.d
    networks:
      - seo_ai_network
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U seo_ai_user -d seo_ai_db"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 30s

  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: seo_ai_backend
    restart: unless-stopped
    environment:
      - DATABASE_URL=postgresql://seo_ai_user:seo_ai_secure_password_2024@postgres:5432/seo_ai_db
    env_file:
      - ./backend/.env
    ports:
      - "5000:5000"
    volumes:
      - ./backend:/app
      - backend_logs:/app/logs
    networks:
      - seo_ai_network
    depends_on:
      postgres:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  frontend:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: seo_ai_frontend
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/conf.d/default.conf:ro
      - ./ssl:/etc/nginx/ssl:ro  # For SSL certificates
    networks:
      - seo_ai_network
    depends_on:
      backend:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost/"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 30s

  pgadmin:
    image: dpage/pgadmin4:latest
    container_name: seo_ai_pgadmin
    restart: unless-stopped
    environment:
      PGADMIN_DEFAULT_EMAIL: admin@seoai.com
      PGADMIN_DEFAULT_PASSWORD: admin123
      PGADMIN_CONFIG_SERVER_MODE: 'False'
    ports:
      - "8080:80"
    volumes:
      - pgadmin_data:/var/lib/pgadmin
    networks:
      - seo_ai_network
    depends_on:
      postgres:
        condition: service_healthy

volumes:
  postgres_data:
    driver: local
  pgadmin_data:
    driver: local
  backend_logs:
    driver: local

networks:
  seo_ai_network:
    driver: bridge
```

## Deployment

### 1. Build and Start Services
```bash
# Navigate to application directory
cd /opt/seo-ai-app

# Build and start all services
docker-compose up -d --build

# Check service status
docker-compose ps

# View logs
docker-compose logs -f
```

### 2. Initialize Database
```bash
# Wait for services to be healthy, then initialize database
docker-compose exec backend python init_sqlite_schema.py

# Or run migration scripts
docker-compose exec backend python migrate_to_production.py
```

### 3. Verify Deployment
```bash
# Check if all services are running
docker-compose ps

# Test backend API
curl http://localhost:5000/health

# Test frontend
curl http://localhost/

# Check database connection
docker-compose exec postgres psql -U seo_ai_user -d seo_ai_db -c "SELECT version();"
```

## SSL/HTTPS with Docker

### 1. Install Certbot
```bash
# Install certbot
sudo apt install -y certbot

# Stop nginx container temporarily
docker-compose stop frontend

# Obtain SSL certificate
sudo certbot certonly --standalone -d your-domain.com -d www.your-domain.com

# Create SSL directory
mkdir -p ssl

# Copy certificates
sudo cp /etc/letsencrypt/live/your-domain.com/fullchain.pem ssl/
sudo cp /etc/letsencrypt/live/your-domain.com/privkey.pem ssl/
sudo chown $USER:$USER ssl/*
```

### 2. Update Nginx Configuration for SSL
```bash
# Update nginx configuration
nano nginx.conf
```

#### SSL-Enabled Nginx Configuration
```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com www.your-domain.com;
    
    # SSL Configuration
    ssl_certificate /etc/nginx/ssl/fullchain.pem;
    ssl_certificate_key /etc/nginx/ssl/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384:DHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers off;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;
    
    root /usr/share/nginx/html;
    index index.html;
    
    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header X-Content-Type-Options "nosniff" always;
    
    # Handle React Router
    location / {
        try_files $uri $uri/ /index.html;
    }
    
    # API proxy to backend
    location /api/ {
        proxy_pass http://backend:5000/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
        proxy_read_timeout 300s;
        proxy_connect_timeout 75s;
    }
    
    # Static assets caching
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

### 3. Restart Services
```bash
# Restart frontend service
docker-compose up -d --force-recreate frontend
```

### 4. Setup SSL Renewal
```bash
# Create renewal script
nano /opt/seo-ai-app/scripts/renew-ssl.sh
```

#### SSL Renewal Script
```bash
#!/bin/bash

# Stop frontend container
docker-compose -f /opt/seo-ai-app/docker-compose.yml stop frontend

# Renew certificates
certbot renew --standalone

# Copy new certificates
cp /etc/letsencrypt/live/your-domain.com/fullchain.pem /opt/seo-ai-app/ssl/
cp /etc/letsencrypt/live/your-domain.com/privkey.pem /opt/seo-ai-app/ssl/

# Restart frontend container
docker-compose -f /opt/seo-ai-app/docker-compose.yml up -d frontend

echo "SSL certificates renewed successfully"
```

```bash
# Make script executable
chmod +x /opt/seo-ai-app/scripts/renew-ssl.sh

# Setup cron job for automatic renewal
sudo crontab -e

# Add this line for monthly renewal
0 3 1 * * /opt/seo-ai-app/scripts/renew-ssl.sh >> /opt/seo-ai-app/logs/ssl-renewal.log 2>&1
```

## Monitoring & Maintenance

### 1. Container Monitoring
```bash
# View running containers
docker-compose ps

# View container logs
docker-compose logs -f [service_name]

# Monitor resource usage
docker stats

# View container health
docker-compose exec backend curl -f http://localhost:5000/health
```

### 2. Database Backup
```bash
# Create backup script
nano /opt/seo-ai-app/scripts/backup-docker.sh
```

#### Docker Backup Script
```bash
#!/bin/bash

BACKUP_DIR="/opt/seo-ai-app/backups"
DATE=$(date +%Y%m%d_%H%M%S)

# Create backup directory
mkdir -p $BACKUP_DIR

# Database backup
docker-compose exec -T postgres pg_dump -U seo_ai_user seo_ai_db | gzip > $BACKUP_DIR/db_backup_$DATE.sql.gz

# Application backup (excluding volumes)
tar -czf $BACKUP_DIR/app_backup_$DATE.tar.gz -C /opt/seo-ai-app --exclude=backups --exclude=ssl .

# Keep only last 7 days of backups
find $BACKUP_DIR -name "*.gz" -mtime +7 -delete

echo "Docker backup completed: $DATE"
```

```bash
# Make script executable
chmod +x /opt/seo-ai-app/scripts/backup-docker.sh

# Setup daily backup
sudo crontab -e

# Add this line for daily backup at 2 AM
0 2 * * * /opt/seo-ai-app/scripts/backup-docker.sh >> /opt/seo-ai-app/logs/backup.log 2>&1
```

### 3. Update and Maintenance
```bash
# Update application
cd /opt/seo-ai-app
git pull origin main

# Rebuild and restart services
docker-compose up -d --build

# Clean up unused images and containers
docker system prune -f

# View disk usage
docker system df
```

## Troubleshooting

### Common Docker Issues

#### 1. Container Won't Start
```bash
# Check container status
docker-compose ps

# View container logs
docker-compose logs [service_name]

# Restart specific service
docker-compose restart [service_name]

# Rebuild and restart
docker-compose up -d --build [service_name]
```

#### 2. Database Connection Issues
```bash
# Check PostgreSQL container
docker-compose logs postgres

# Test database connection
docker-compose exec postgres psql -U seo_ai_user -d seo_ai_db -c "SELECT version();"

# Check network connectivity
docker-compose exec backend ping postgres
```

#### 3. Port Conflicts
```bash
# Check what's using the port
sudo netstat -tlnp | grep :80
sudo netstat -tlnp | grep :5000

# Stop conflicting services
sudo systemctl stop apache2  # if Apache is running
sudo systemctl stop nginx    # if system Nginx is running
```

#### 4. SSL Issues
```bash
# Check SSL certificates
openssl x509 -in ssl/fullchain.pem -text -noout | grep "Not After"

# Test SSL configuration
docker-compose exec frontend nginx -t

# Restart frontend with new SSL config
docker-compose up -d --force-recreate frontend
```

#### 5. Performance Issues
```bash
# Monitor container resources
docker stats

# Check disk space
df -h
docker system df

# Clean up unused resources
docker system prune -a
```

### Useful Docker Commands
```bash
# View all containers
docker ps -a

# View container logs
docker logs [container_name]

# Execute command in container
docker exec -it [container_name] bash

# Copy files to/from container
docker cp file.txt [container_name]:/path/to/destination
docker cp [container_name]:/path/to/file.txt ./

# Remove all stopped containers
docker container prune

# Remove unused images
docker image prune -a

# View Docker networks
docker network ls

# Inspect network
docker network inspect seo-ai-app_seo_ai_network
```

This Docker deployment guide provides a containerized approach to deploying your SEO AI application, offering better isolation, scalability, and easier maintenance compared to traditional deployment methods.