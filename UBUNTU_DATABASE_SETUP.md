# Ubuntu Database Setup Guide for SEO AI Application

This guide covers setting up the database environment for your SEO AI application on Ubuntu server.

## Prerequisites

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Install Python and pip
sudo apt install python3 python3-pip python3-venv -y

# Install SQLite (usually pre-installed)
sudo apt install sqlite3 -y

# Install PostgreSQL (recommended for production)
sudo apt install postgresql postgresql-contrib -y

# Install MySQL (alternative option)
sudo apt install mysql-server -y
```

## Option 1: SQLite Setup (Development/Small Scale)

### 1. Create Application Directory
```bash
# Create application directory
sudo mkdir -p /opt/seo-ai-app
sudo chown $USER:$USER /opt/seo-ai-app
cd /opt/seo-ai-app

# Clone or upload your application files
# git clone <your-repo-url> .
```

### 2. Setup Python Environment
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Initialize SQLite Databases
```bash
# Create database directory
mkdir -p /opt/seo-ai-app/backend/databases

# Set proper permissions
chmod 755 /opt/seo-ai-app/backend/databases

# Initialize databases using your scripts
cd /opt/seo-ai-app/backend
python scripts/init_models_db.py
python scripts/seed_training_data.py
```

### 4. Database File Permissions
```bash
# Set proper ownership and permissions for database files
sudo chown -R www-data:www-data /opt/seo-ai-app/backend/*.db
sudo chmod 664 /opt/seo-ai-app/backend/*.db
sudo chmod 775 /opt/seo-ai-app/backend/
```

## Option 2: PostgreSQL Setup (Recommended for Production)

### 1. Configure PostgreSQL
```bash
# Start and enable PostgreSQL
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Switch to postgres user
sudo -u postgres psql
```

### 2. Create Database and User
```sql
-- In PostgreSQL shell
CREATE DATABASE seo_ai_db;
CREATE USER seo_ai_user WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE seo_ai_db TO seo_ai_user;
ALTER USER seo_ai_user CREATEDB;
\q
```

### 3. Update Application Configuration
Create a production configuration file:

```bash
# Create environment file
nano /opt/seo-ai-app/backend/.env.production
```

Add the following content:
```env
# Database Configuration
DATABASE_TYPE=postgresql
DATABASE_HOST=localhost
DATABASE_PORT=5432
DATABASE_NAME=seo_ai_db
DATABASE_USER=seo_ai_user
DATABASE_PASSWORD=your_secure_password

# Flask Configuration
FLASK_ENV=production
SECRET_KEY=your_secret_key_here

# AI Model Paths
AI_MODELS_PATH=/opt/seo-ai-app/backend/ai_models
AI_DATA_PATH=/opt/seo-ai-app/backend/ai_data
```

### 4. Install PostgreSQL Python Driver
```bash
# Activate virtual environment
source /opt/seo-ai-app/venv/bin/activate

# Install psycopg2
pip install psycopg2-binary
```

## Option 3: MySQL Setup (Alternative)

### 1. Configure MySQL
```bash
# Secure MySQL installation
sudo mysql_secure_installation

# Login to MySQL
sudo mysql -u root -p
```

### 2. Create Database and User
```sql
-- In MySQL shell
CREATE DATABASE seo_ai_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'seo_ai_user'@'localhost' IDENTIFIED BY 'your_secure_password';
GRANT ALL PRIVILEGES ON seo_ai_db.* TO 'seo_ai_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

### 3. Install MySQL Python Driver
```bash
# Activate virtual environment
source /opt/seo-ai-app/venv/bin/activate

# Install MySQL connector
pip install mysql-connector-python
```

## Database Migration Script

Create a migration script for production deployment:

```bash
# Create migration script
nano /opt/seo-ai-app/backend/migrate_to_production.py
```

## Systemd Service Setup

### 1. Create Service File
```bash
sudo nano /etc/systemd/system/seo-ai-backend.service
```

Add the following content:
```ini
[Unit]
Description=SEO AI Backend Service
After=network.target

[Service]
Type=simple
User=www-data
Group=www-data
WorkingDirectory=/opt/seo-ai-app/backend
Environment=PATH=/opt/seo-ai-app/venv/bin
ExecStart=/opt/seo-ai-app/venv/bin/python app.py
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

### 2. Enable and Start Service
```bash
# Reload systemd
sudo systemctl daemon-reload

# Enable service
sudo systemctl enable seo-ai-backend

# Start service
sudo systemctl start seo-ai-backend

# Check status
sudo systemctl status seo-ai-backend
```

## Nginx Configuration

### 1. Install Nginx
```bash
sudo apt install nginx -y
```

### 2. Create Nginx Configuration
```bash
sudo nano /etc/nginx/sites-available/seo-ai-app
```

Add the following content:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        root /opt/seo-ai-app/dist;
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 3. Enable Site
```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/seo-ai-app /etc/nginx/sites-enabled/

# Test configuration
sudo nginx -t

# Restart Nginx
sudo systemctl restart nginx
```

## Database Backup Script

Create an automated backup script:

```bash
# Create backup script
sudo nano /opt/seo-ai-app/scripts/backup_database.sh
```

## Security Considerations

### 1. Firewall Configuration
```bash
# Enable UFW
sudo ufw enable

# Allow SSH
sudo ufw allow ssh

# Allow HTTP and HTTPS
sudo ufw allow 80
sudo ufw allow 443

# Allow only local database connections
sudo ufw deny 5432  # PostgreSQL
sudo ufw deny 3306  # MySQL
```

### 2. Database Security
```bash
# For PostgreSQL
sudo nano /etc/postgresql/*/main/postgresql.conf
# Set: listen_addresses = 'localhost'

sudo nano /etc/postgresql/*/main/pg_hba.conf
# Ensure only local connections are allowed
```

## Monitoring and Logs

### 1. Log Files
```bash
# Application logs
tail -f /opt/seo-ai-app/backend/app.log

# System service logs
sudo journalctl -u seo-ai-backend -f

# Database logs (PostgreSQL)
sudo tail -f /var/log/postgresql/postgresql-*-main.log
```

### 2. Database Monitoring
```bash
# PostgreSQL monitoring
sudo -u postgres psql -c "SELECT * FROM pg_stat_activity;"

# Check database size
sudo -u postgres psql -c "SELECT pg_size_pretty(pg_database_size('seo_ai_db'));"
```

## Troubleshooting

### Common Issues and Solutions

1. **Permission Denied Errors**
   ```bash
   sudo chown -R www-data:www-data /opt/seo-ai-app
   sudo chmod -R 755 /opt/seo-ai-app
   ```

2. **Database Connection Issues**
   ```bash
   # Check if database service is running
   sudo systemctl status postgresql
   sudo systemctl status mysql
   
   # Test database connection
   psql -h localhost -U seo_ai_user -d seo_ai_db
   ```

3. **Port Already in Use**
   ```bash
   # Find process using port 5000
   sudo lsof -i :5000
   
   # Kill process if needed
   sudo kill -9 <PID>
   ```

## Performance Optimization

### 1. Database Optimization
```sql
-- PostgreSQL optimization
ALTER SYSTEM SET shared_buffers = '256MB';
ALTER SYSTEM SET effective_cache_size = '1GB';
ALTER SYSTEM SET maintenance_work_mem = '64MB';
SELECT pg_reload_conf();
```

### 2. Connection Pooling
Consider implementing connection pooling for better performance:
```bash
pip install SQLAlchemy psycopg2-pool
```

This guide provides a comprehensive setup for deploying your SEO AI application database on Ubuntu. Choose the database option that best fits your needs and scale requirements.