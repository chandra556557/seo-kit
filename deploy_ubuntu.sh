#!/bin/bash

# SEO AI Application Ubuntu Deployment Script
# This script automates the deployment of the SEO AI application on Ubuntu

set -e  # Exit on any error

# Configuration
APP_NAME="seo-ai-app"
APP_DIR="/opt/$APP_NAME"
APP_USER="seo-ai"
DB_NAME="seo_ai_db"
DB_USER="seo_ai_user"
DOMAIN="your-domain.com"  # Change this to your domain

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${BLUE}=== $1 ===${NC}"
}

# Function to check if running as root
check_root() {
    if [ "$EUID" -ne 0 ]; then
        print_error "This script must be run as root (use sudo)"
        exit 1
    fi
}

# Function to update system packages
update_system() {
    print_header "Updating System Packages"
    apt update && apt upgrade -y
    print_status "System packages updated successfully"
}

# Function to install required packages
install_packages() {
    print_header "Installing Required Packages"
    
    # Essential packages
    apt install -y \
        python3 \
        python3-pip \
        python3-venv \
        python3-dev \
        build-essential \
        sqlite3 \
        nginx \
        supervisor \
        git \
        curl \
        wget \
        unzip \
        htop \
        ufw \
        fail2ban \
        logrotate
    
    print_status "Essential packages installed"
}

# Function to install database (PostgreSQL by default)
install_database() {
    print_header "Installing PostgreSQL Database"
    
    apt install -y postgresql postgresql-contrib
    systemctl start postgresql
    systemctl enable postgresql
    
    print_status "PostgreSQL installed and started"
}

# Function to create application user
create_app_user() {
    print_header "Creating Application User"
    
    if ! id "$APP_USER" &>/dev/null; then
        useradd -r -s /bin/bash -d "$APP_DIR" "$APP_USER"
        print_status "Created user: $APP_USER"
    else
        print_warning "User $APP_USER already exists"
    fi
}

# Function to setup application directory
setup_app_directory() {
    print_header "Setting Up Application Directory"
    
    mkdir -p "$APP_DIR"
    mkdir -p "$APP_DIR/backups"
    mkdir -p "$APP_DIR/logs"
    
    # Copy application files (assuming they're in current directory)
    if [ -d "./backend" ]; then
        cp -r ./backend "$APP_DIR/"
        cp -r ./src "$APP_DIR/"
        cp -r ./public "$APP_DIR/" 2>/dev/null || true
        cp package*.json "$APP_DIR/" 2>/dev/null || true
        cp *.md "$APP_DIR/" 2>/dev/null || true
    else
        print_error "Backend directory not found. Please run this script from the project root."
        exit 1
    fi
    
    chown -R "$APP_USER:$APP_USER" "$APP_DIR"
    print_status "Application directory setup completed"
}

# Function to setup Python environment
setup_python_environment() {
    print_header "Setting Up Python Environment"
    
    cd "$APP_DIR/backend"
    
    # Create virtual environment
    sudo -u "$APP_USER" python3 -m venv venv
    
    # Install Python dependencies
    sudo -u "$APP_USER" ./venv/bin/pip install --upgrade pip
    sudo -u "$APP_USER" ./venv/bin/pip install -r requirements.txt
    
    # Install additional production dependencies
    sudo -u "$APP_USER" ./venv/bin/pip install \
        psycopg2-binary \
        gunicorn \
        gevent
    
    print_status "Python environment setup completed"
}

# Function to setup database
setup_database() {
    print_header "Setting Up Database"
    
    # Generate random password
    DB_PASSWORD=$(openssl rand -base64 32)
    
    # Create database and user
    sudo -u postgres psql << EOF
CREATE DATABASE $DB_NAME;
CREATE USER $DB_USER WITH PASSWORD '$DB_PASSWORD';
GRANT ALL PRIVILEGES ON DATABASE $DB_NAME TO $DB_USER;
ALTER USER $DB_USER CREATEDB;
\q
EOF
    
    # Create environment file
    cat > "$APP_DIR/backend/.env.production" << EOF
# Database Configuration
DATABASE_TYPE=postgresql
DATABASE_HOST=localhost
DATABASE_PORT=5432
DATABASE_NAME=$DB_NAME
DATABASE_USER=$DB_USER
DATABASE_PASSWORD=$DB_PASSWORD

# Flask Configuration
FLASK_ENV=production
SECRET_KEY=$(openssl rand -base64 32)

# AI Model Paths
AI_MODELS_PATH=$APP_DIR/backend/ai_models
AI_DATA_PATH=$APP_DIR/backend/ai_data

# Logging
LOG_LEVEL=INFO
LOG_FILE=$APP_DIR/logs/app.log
EOF
    
    chown "$APP_USER:$APP_USER" "$APP_DIR/backend/.env.production"
    chmod 600 "$APP_DIR/backend/.env.production"
    
    print_status "Database setup completed"
    print_warning "Database password saved to .env.production file"
}

# Function to migrate database
migrate_database() {
    print_header "Migrating Database"
    
    cd "$APP_DIR/backend"
    
    # Make migration script executable
    chmod +x migrate_to_production.py
    
    # Run migration
    sudo -u "$APP_USER" ./venv/bin/python migrate_to_production.py \
        --config db_config.json \
        --backup \
        --db-type postgresql
    
    print_status "Database migration completed"
}

# Function to build frontend
build_frontend() {
    print_header "Building Frontend"
    
    cd "$APP_DIR"
    
    # Install Node.js if not present
    if ! command -v node &> /dev/null; then
        curl -fsSL https://deb.nodesource.com/setup_18.x | bash -
        apt-get install -y nodejs
    fi
    
    # Install dependencies and build
    sudo -u "$APP_USER" npm install
    sudo -u "$APP_USER" npm run build
    
    print_status "Frontend build completed"
}

# Function to setup Nginx
setup_nginx() {
    print_header "Setting Up Nginx"
    
    # Create Nginx configuration
    cat > "/etc/nginx/sites-available/$APP_NAME" << EOF
server {
    listen 80;
    server_name $DOMAIN www.$DOMAIN;
    
    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Referrer-Policy "no-referrer-when-downgrade" always;
    add_header Content-Security-Policy "default-src 'self' http: https: data: blob: 'unsafe-inline'" always;
    
    # Frontend
    location / {
        root $APP_DIR/dist;
        try_files \$uri \$uri/ /index.html;
        
        # Cache static assets
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
            expires 1y;
            add_header Cache-Control "public, immutable";
        }
    }
    
    # Backend API
    location /api {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
    
    # Logs
    access_log $APP_DIR/logs/nginx_access.log;
    error_log $APP_DIR/logs/nginx_error.log;
}
EOF
    
    # Enable site
    ln -sf "/etc/nginx/sites-available/$APP_NAME" "/etc/nginx/sites-enabled/"
    rm -f /etc/nginx/sites-enabled/default
    
    # Test configuration
    nginx -t
    systemctl restart nginx
    systemctl enable nginx
    
    print_status "Nginx setup completed"
}

# Function to setup Supervisor
setup_supervisor() {
    print_header "Setting Up Supervisor"
    
    # Create Supervisor configuration
    cat > "/etc/supervisor/conf.d/$APP_NAME.conf" << EOF
[program:$APP_NAME]
command=$APP_DIR/backend/venv/bin/gunicorn --bind 127.0.0.1:5000 --workers 4 --worker-class gevent --timeout 120 app:app
directory=$APP_DIR/backend
user=$APP_USER
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=$APP_DIR/logs/app.log
environment=FLASK_ENV=production
EOF
    
    # Update Supervisor
    supervisorctl reread
    supervisorctl update
    supervisorctl start "$APP_NAME"
    
    print_status "Supervisor setup completed"
}

# Function to setup firewall
setup_firewall() {
    print_header "Setting Up Firewall"
    
    # Enable UFW
    ufw --force enable
    
    # Allow SSH
    ufw allow ssh
    
    # Allow HTTP and HTTPS
    ufw allow 80
    ufw allow 443
    
    # Deny database ports from external access
    ufw deny 5432  # PostgreSQL
    ufw deny 3306  # MySQL
    
    print_status "Firewall setup completed"
}

# Function to setup SSL certificate
setup_ssl() {
    print_header "Setting Up SSL Certificate"
    
    # Install Certbot
    apt install -y certbot python3-certbot-nginx
    
    # Get certificate (this will fail if domain is not pointing to server)
    if certbot --nginx -d "$DOMAIN" -d "www.$DOMAIN" --non-interactive --agree-tos --email "admin@$DOMAIN"; then
        print_status "SSL certificate installed successfully"
    else
        print_warning "SSL certificate installation failed. You may need to configure DNS first."
    fi
}

# Function to setup backup cron job
setup_backup_cron() {
    print_header "Setting Up Backup Cron Job"
    
    # Make backup script executable
    chmod +x "$APP_DIR/backend/scripts/backup_database.sh"
    
    # Add cron job for daily backups at 2 AM
    (crontab -u "$APP_USER" -l 2>/dev/null; echo "0 2 * * * $APP_DIR/backend/scripts/backup_database.sh") | crontab -u "$APP_USER" -
    
    print_status "Backup cron job setup completed"
}

# Function to setup log rotation
setup_log_rotation() {
    print_header "Setting Up Log Rotation"
    
    cat > "/etc/logrotate.d/$APP_NAME" << EOF
$APP_DIR/logs/*.log {
    daily
    missingok
    rotate 52
    compress
    delaycompress
    notifempty
    create 644 $APP_USER $APP_USER
    postrotate
        supervisorctl restart $APP_NAME
    endscript
}
EOF
    
    print_status "Log rotation setup completed"
}

# Function to run post-deployment tests
run_tests() {
    print_header "Running Post-Deployment Tests"
    
    # Test backend
    if curl -f http://localhost:5000/api/health > /dev/null 2>&1; then
        print_status "Backend health check passed"
    else
        print_error "Backend health check failed"
    fi
    
    # Test frontend
    if curl -f http://localhost/ > /dev/null 2>&1; then
        print_status "Frontend accessibility check passed"
    else
        print_error "Frontend accessibility check failed"
    fi
    
    # Test database connection
    if sudo -u "$APP_USER" "$APP_DIR/backend/venv/bin/python" -c "
import sys
sys.path.append('$APP_DIR/backend')
from utils.database import get_db_connection
try:
    conn = get_db_connection()
    conn.close()
    print('Database connection successful')
except Exception as e:
    print(f'Database connection failed: {e}')
    sys.exit(1)
"; then
        print_status "Database connection test passed"
    else
        print_error "Database connection test failed"
    fi
}

# Function to display deployment summary
show_summary() {
    print_header "Deployment Summary"
    
    echo -e "${GREEN}✓${NC} Application deployed to: $APP_DIR"
    echo -e "${GREEN}✓${NC} Database: PostgreSQL ($DB_NAME)"
    echo -e "${GREEN}✓${NC} Web server: Nginx"
    echo -e "${GREEN}✓${NC} Process manager: Supervisor"
    echo -e "${GREEN}✓${NC} Firewall: UFW enabled"
    echo -e "${GREEN}✓${NC} Backups: Daily at 2 AM"
    echo -e "${GREEN}✓${NC} Log rotation: Configured"
    
    echo ""
    echo "Next steps:"
    echo "1. Point your domain ($DOMAIN) to this server's IP address"
    echo "2. Run: certbot --nginx -d $DOMAIN -d www.$DOMAIN (for SSL)"
    echo "3. Monitor logs: tail -f $APP_DIR/logs/app.log"
    echo "4. Check status: supervisorctl status $APP_NAME"
    
    echo ""
    echo "Important files:"
    echo "- Application: $APP_DIR"
    echo "- Configuration: $APP_DIR/backend/.env.production"
    echo "- Logs: $APP_DIR/logs/"
    echo "- Backups: $APP_DIR/backups/"
}

# Main deployment function
main() {
    print_header "Starting SEO AI Application Deployment"
    
    check_root
    update_system
    install_packages
    install_database
    create_app_user
    setup_app_directory
    setup_python_environment
    setup_database
    migrate_database
    build_frontend
    setup_nginx
    setup_supervisor
    setup_firewall
    setup_backup_cron
    setup_log_rotation
    
    # Optional SSL setup (comment out if domain is not ready)
    # setup_ssl
    
    run_tests
    show_summary
    
    print_status "Deployment completed successfully!"
}

# Run main function
main "$@"