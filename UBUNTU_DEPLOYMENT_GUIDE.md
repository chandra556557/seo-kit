# Ubuntu Deployment Guide for SEO AI Application

This comprehensive guide will help you deploy the SEO AI application on Ubuntu server with both development and production configurations.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [System Setup](#system-setup)
3. [Database Configuration](#database-configuration)
4. [Application Deployment](#application-deployment)
5. [Web Server Configuration](#web-server-configuration)
6. [SSL/HTTPS Setup](#ssl-https-setup)
7. [Process Management](#process-management)
8. [Monitoring & Logging](#monitoring--logging)
9. [Backup & Maintenance](#backup--maintenance)
10. [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements
- Ubuntu 20.04 LTS or later
- Minimum 2GB RAM (4GB recommended)
- 20GB free disk space
- Root or sudo access
- Domain name (for production)

### Required Software
- Python 3.8+
- Node.js 18+
- PostgreSQL 13+ (recommended) or SQLite
- Nginx (web server)
- PM2 (process manager)
- Git

## System Setup

### 1. Update System Packages
```bash
# Update package lists and upgrade system
sudo apt update && sudo apt upgrade -y

# Install essential packages
sudo apt install -y curl wget git unzip software-properties-common apt-transport-https ca-certificates gnupg lsb-release
```

### 2. Install Python and Dependencies
```bash
# Install Python and pip
sudo apt install -y python3 python3-pip python3-venv python3-dev

# Install build essentials for Python packages
sudo apt install -y build-essential libssl-dev libffi-dev python3-setuptools

# Verify Python installation
python3 --version
pip3 --version
```

### 3. Install Node.js and npm
```bash
# Install Node.js 18.x LTS
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs

# Verify installation
node --version
npm --version

# Install PM2 globally
sudo npm install -g pm2
```

### 4. Install PostgreSQL
```bash
# Install PostgreSQL
sudo apt install -y postgresql postgresql-contrib postgresql-client

# Start and enable PostgreSQL
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Verify installation
sudo systemctl status postgresql
```

### 5. Install Nginx
```bash
# Install Nginx
sudo apt install -y nginx

# Start and enable Nginx
sudo systemctl start nginx
sudo systemctl enable nginx

# Verify installation
sudo systemctl status nginx
```

## Database Configuration

### PostgreSQL Setup (Recommended for Production)

#### 1. Create Database and User
```bash
# Switch to postgres user
sudo -u postgres psql

# In PostgreSQL shell, create database and user
CREATE DATABASE seo_ai_db;
CREATE USER seo_ai_user WITH ENCRYPTED PASSWORD 'your_secure_password_here';
GRANT ALL PRIVILEGES ON DATABASE seo_ai_db TO seo_ai_user;
ALTER USER seo_ai_user CREATEDB;
\q
```

#### 2. Configure PostgreSQL
```bash
# Edit PostgreSQL configuration
sudo nano /etc/postgresql/*/main/postgresql.conf

# Find and modify these lines:
listen_addresses = 'localhost'
port = 5432

# Edit pg_hba.conf for authentication
sudo nano /etc/postgresql/*/main/pg_hba.conf

# Add this line for local connections:
local   seo_ai_db    seo_ai_user                     md5

# Restart PostgreSQL
sudo systemctl restart postgresql
```

### Alternative: SQLite Setup (Development)
```bash
# SQLite is usually pre-installed, but install if needed
sudo apt install -y sqlite3

# Create database directory
sudo mkdir -p /opt/seo-ai-app/databases
sudo chown $USER:$USER /opt/seo-ai-app/databases
```

## Application Deployment

### 1. Create Application User and Directory
```bash
# Create application user
sudo useradd -r -s /bin/bash -d /opt/seo-ai-app seo-ai

# Create application directory
sudo mkdir -p /opt/seo-ai-app
sudo chown seo-ai:seo-ai /opt/seo-ai-app
```

### 2. Deploy Application Files
```bash
# Switch to application directory
cd /opt/seo-ai-app

# Clone repository (replace with your repo URL)
sudo -u seo-ai git clone https://github.com/your-username/seo-ai-app.git .

# Or upload files manually
# sudo -u seo-ai scp -r /path/to/your/app/* /opt/seo-ai-app/
```

### 3. Backend Setup
```bash
# Navigate to backend directory
cd /opt/seo-ai-app/backend

# Create Python virtual environment
sudo -u seo-ai python3 -m venv venv

# Activate virtual environment
sudo -u seo-ai bash -c "source venv/bin/activate && pip install --upgrade pip"

# Install Python dependencies
sudo -u seo-ai bash -c "source venv/bin/activate && pip install -r requirements.txt"

# Create environment file
sudo -u seo-ai cp .env.example .env
sudo -u seo-ai nano .env
```

#### Backend Environment Configuration (.env)
```bash
# Database Configuration
DATABASE_TYPE=postgresql  # or sqlite
DATABASE_URL=postgresql://seo_ai_user:your_secure_password_here@localhost:5432/seo_ai_db

# For SQLite (alternative)
# DATABASE_URL=sqlite:///opt/seo-ai-app/backend/seo_ai_database.db

# Flask Configuration
FLASK_ENV=production
FLASK_DEBUG=False
SECRET_KEY=your_very_secure_secret_key_here

# API Keys (add your actual keys)
OPENAI_API_KEY=your_openai_api_key
GOOGLE_API_KEY=your_google_api_key
SEMRUSH_API_KEY=your_semrush_api_key

# Server Configuration
HOST=127.0.0.1
PORT=5000
```

#### Initialize Database
```bash
# Run database initialization
cd /opt/seo-ai-app/backend
sudo -u seo-ai bash -c "source venv/bin/activate && python init_sqlite_schema.py"

# For PostgreSQL, run migration scripts if available
sudo -u seo-ai bash -c "source venv/bin/activate && python migrate_to_production.py"
```

### 4. Frontend Setup
```bash
# Navigate to project root
cd /opt/seo-ai-app

# Install Node.js dependencies
sudo -u seo-ai npm install

# Build production frontend
sudo -u seo-ai npm run build

# The built files will be in the 'dist' directory
```

## Web Server Configuration

### 1. Nginx Configuration
```bash
# Create Nginx configuration file
sudo nano /etc/nginx/sites-available/seo-ai-app
```

#### Nginx Configuration Content
```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;  # Replace with your domain
    
    # Redirect HTTP to HTTPS (after SSL setup)
    # return 301 https://$server_name$request_uri;
    
    # Root directory for static files
    root /opt/seo-ai-app/dist;
    index index.html;
    
    # Gzip compression
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_proxied expired no-cache no-store private must-revalidate auth;
    gzip_types text/plain text/css text/xml text/javascript application/javascript application/xml+rss application/json;
    
    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Referrer-Policy "no-referrer-when-downgrade" always;
    add_header Content-Security-Policy "default-src 'self' http: https: data: blob: 'unsafe-inline'" always;
    
    # Handle React Router
    location / {
        try_files $uri $uri/ /index.html;
    }
    
    # API proxy to backend
    location /api/ {
        proxy_pass http://127.0.0.1:5000/;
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
    
    # Security: Hide sensitive files
    location ~ /\. {
        deny all;
    }
    
    location ~ /(\.env|\.git|backend/venv|node_modules) {
        deny all;
    }
}
```

#### Enable Nginx Site
```bash
# Enable the site
sudo ln -s /etc/nginx/sites-available/seo-ai-app /etc/nginx/sites-enabled/

# Remove default site
sudo rm -f /etc/nginx/sites-enabled/default

# Test Nginx configuration
sudo nginx -t

# Restart Nginx
sudo systemctl restart nginx
```

## SSL/HTTPS Setup

### 1. Install Certbot
```bash
# Install Certbot
sudo apt install -y certbot python3-certbot-nginx

# Obtain SSL certificate
sudo certbot --nginx -d your-domain.com -d www.your-domain.com

# Test automatic renewal
sudo certbot renew --dry-run
```

### 2. Update Nginx Configuration for HTTPS
After SSL setup, update your Nginx configuration to redirect HTTP to HTTPS by uncommenting the redirect line.

## Process Management

### 1. Create PM2 Ecosystem File
```bash
# Create PM2 configuration
sudo -u seo-ai nano /opt/seo-ai-app/ecosystem.config.js
```

#### PM2 Configuration Content
```javascript
module.exports = {
  apps: [
    {
      name: 'seo-ai-backend',
      script: '/opt/seo-ai-app/backend/venv/bin/python',
      args: '/opt/seo-ai-app/backend/app.py',
      cwd: '/opt/seo-ai-app/backend',
      user: 'seo-ai',
      instances: 1,
      exec_mode: 'fork',
      env: {
        FLASK_ENV: 'production',
        PYTHONPATH: '/opt/seo-ai-app/backend'
      },
      error_file: '/opt/seo-ai-app/logs/backend-error.log',
      out_file: '/opt/seo-ai-app/logs/backend-out.log',
      log_file: '/opt/seo-ai-app/logs/backend-combined.log',
      time: true,
      autorestart: true,
      max_restarts: 10,
      min_uptime: '10s',
      max_memory_restart: '1G'
    }
  ]
};
```

### 2. Setup PM2
```bash
# Create logs directory
sudo -u seo-ai mkdir -p /opt/seo-ai-app/logs

# Start application with PM2
cd /opt/seo-ai-app
sudo -u seo-ai pm2 start ecosystem.config.js

# Save PM2 configuration
sudo -u seo-ai pm2 save

# Setup PM2 startup script
sudo env PATH=$PATH:/usr/bin pm2 startup systemd -u seo-ai --hp /opt/seo-ai-app
```

### 3. PM2 Management Commands
```bash
# View running processes
sudo -u seo-ai pm2 list

# View logs
sudo -u seo-ai pm2 logs

# Restart application
sudo -u seo-ai pm2 restart seo-ai-backend

# Stop application
sudo -u seo-ai pm2 stop seo-ai-backend

# Monitor resources
sudo -u seo-ai pm2 monit
```

## Monitoring & Logging

### 1. Setup Log Rotation
```bash
# Create logrotate configuration
sudo nano /etc/logrotate.d/seo-ai-app
```

#### Logrotate Configuration
```
/opt/seo-ai-app/logs/*.log {
    daily
    missingok
    rotate 52
    compress
    delaycompress
    notifempty
    create 644 seo-ai seo-ai
    postrotate
        sudo -u seo-ai pm2 reloadLogs
    endscript
}
```

### 2. System Monitoring
```bash
# Install monitoring tools
sudo apt install -y htop iotop nethogs

# Monitor system resources
htop

# Monitor disk usage
df -h

# Monitor application logs
tail -f /opt/seo-ai-app/logs/backend-combined.log
```

## Backup & Maintenance

### 1. Database Backup Script
```bash
# Create backup script
sudo nano /opt/seo-ai-app/scripts/backup.sh
```

#### Backup Script Content
```bash
#!/bin/bash

# Configuration
BACKUP_DIR="/opt/seo-ai-app/backups"
DATE=$(date +%Y%m%d_%H%M%S)
DB_NAME="seo_ai_db"
DB_USER="seo_ai_user"

# Create backup directory
mkdir -p $BACKUP_DIR

# PostgreSQL backup
pg_dump -U $DB_USER -h localhost $DB_NAME | gzip > $BACKUP_DIR/db_backup_$DATE.sql.gz

# Application files backup
tar -czf $BACKUP_DIR/app_backup_$DATE.tar.gz -C /opt/seo-ai-app --exclude=venv --exclude=node_modules --exclude=logs --exclude=backups .

# Keep only last 7 days of backups
find $BACKUP_DIR -name "*.gz" -mtime +7 -delete

echo "Backup completed: $DATE"
```

#### Make Script Executable and Setup Cron
```bash
# Make script executable
sudo chmod +x /opt/seo-ai-app/scripts/backup.sh

# Setup daily backup cron job
sudo crontab -e

# Add this line for daily backup at 2 AM
0 2 * * * /opt/seo-ai-app/scripts/backup.sh >> /opt/seo-ai-app/logs/backup.log 2>&1
```

### 2. Update Script
```bash
# Create update script
sudo nano /opt/seo-ai-app/scripts/update.sh
```

#### Update Script Content
```bash
#!/bin/bash

cd /opt/seo-ai-app

# Pull latest changes
sudo -u seo-ai git pull origin main

# Update backend dependencies
cd backend
sudo -u seo-ai bash -c "source venv/bin/activate && pip install -r requirements.txt"

# Update frontend dependencies and rebuild
cd ..
sudo -u seo-ai npm install
sudo -u seo-ai npm run build

# Restart application
sudo -u seo-ai pm2 restart seo-ai-backend

echo "Application updated successfully"
```

## Troubleshooting

### Common Issues and Solutions

#### 1. Application Won't Start
```bash
# Check PM2 status
sudo -u seo-ai pm2 list

# Check logs
sudo -u seo-ai pm2 logs seo-ai-backend

# Check if port is in use
sudo netstat -tlnp | grep :5000

# Restart application
sudo -u seo-ai pm2 restart seo-ai-backend
```

#### 2. Database Connection Issues
```bash
# Test PostgreSQL connection
sudo -u postgres psql -c "SELECT version();"

# Check if database exists
sudo -u postgres psql -l | grep seo_ai_db

# Test application database connection
cd /opt/seo-ai-app/backend
sudo -u seo-ai bash -c "source venv/bin/activate && python test_connection.py"
```

#### 3. Nginx Issues
```bash
# Test Nginx configuration
sudo nginx -t

# Check Nginx status
sudo systemctl status nginx

# Check Nginx error logs
sudo tail -f /var/log/nginx/error.log

# Restart Nginx
sudo systemctl restart nginx
```

#### 4. SSL Certificate Issues
```bash
# Check certificate status
sudo certbot certificates

# Renew certificates manually
sudo certbot renew

# Check certificate expiration
openssl x509 -in /etc/letsencrypt/live/your-domain.com/cert.pem -text -noout | grep "Not After"
```

#### 5. Performance Issues
```bash
# Monitor system resources
htop

# Check disk space
df -h

# Monitor application performance
sudo -u seo-ai pm2 monit

# Check database performance
sudo -u postgres psql seo_ai_db -c "SELECT * FROM pg_stat_activity;"
```

### Log Locations
- Application logs: `/opt/seo-ai-app/logs/`
- Nginx logs: `/var/log/nginx/`
- PostgreSQL logs: `/var/log/postgresql/`
- System logs: `/var/log/syslog`

### Useful Commands
```bash
# Check all services status
sudo systemctl status nginx postgresql

# Restart all services
sudo systemctl restart nginx postgresql
sudo -u seo-ai pm2 restart all

# Check open ports
sudo netstat -tlnp

# Check disk usage
du -sh /opt/seo-ai-app/*

# Monitor real-time logs
tail -f /opt/seo-ai-app/logs/backend-combined.log
```

## Security Considerations

1. **Firewall Configuration**
```bash
# Enable UFW firewall
sudo ufw enable

# Allow SSH, HTTP, and HTTPS
sudo ufw allow ssh
sudo ufw allow 'Nginx Full'

# Check firewall status
sudo ufw status
```

2. **Regular Updates**
```bash
# Setup automatic security updates
sudo apt install unattended-upgrades
sudo dpkg-reconfigure -plow unattended-upgrades
```

3. **File Permissions**
```bash
# Ensure proper file permissions
sudo chown -R seo-ai:seo-ai /opt/seo-ai-app
sudo chmod -R 755 /opt/seo-ai-app
sudo chmod 600 /opt/seo-ai-app/backend/.env
```

This comprehensive guide should help you successfully deploy your SEO AI application on Ubuntu. Remember to replace placeholder values (domain names, passwords, API keys) with your actual values before deployment.