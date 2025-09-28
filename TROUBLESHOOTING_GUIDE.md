# Troubleshooting Guide for SEO AI Application

This guide provides solutions for common issues encountered during deployment and operation of the SEO AI application on Ubuntu.

## Table of Contents
1. [Installation Issues](#installation-issues)
2. [Database Problems](#database-problems)
3. [Backend API Issues](#backend-api-issues)
4. [Frontend Issues](#frontend-issues)
5. [SSL/HTTPS Problems](#sslhttps-problems)
6. [Performance Issues](#performance-issues)
7. [Docker-Specific Issues](#docker-specific-issues)
8. [Monitoring & Logging](#monitoring--logging)
9. [Security Issues](#security-issues)
10. [Emergency Procedures](#emergency-procedures)

## Installation Issues

### 1. Python Dependencies Installation Fails

**Symptoms:**
- `pip install` fails with compilation errors
- Missing system dependencies
- Version conflicts

**Solutions:**
```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Install build essentials
sudo apt install -y build-essential python3-dev python3-pip python3-venv

# Install system dependencies for common packages
sudo apt install -y libpq-dev libssl-dev libffi-dev libjpeg-dev zlib1g-dev

# Create fresh virtual environment
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip setuptools wheel

# Install requirements with verbose output
pip install -r requirements.txt -v
```

**Alternative Solutions:**
```bash
# Use system packages for problematic dependencies
sudo apt install -y python3-psycopg2 python3-numpy python3-scipy

# Install from wheel files
pip install --only-binary=all -r requirements.txt

# Use conda instead of pip
conda create -n seo_ai python=3.11
conda activate seo_ai
conda install --file requirements.txt
```

### 2. Node.js/npm Installation Issues

**Symptoms:**
- `npm install` fails
- Node version incompatibility
- Permission errors

**Solutions:**
```bash
# Install Node.js via NodeSource repository
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs

# Fix npm permissions
mkdir ~/.npm-global
npm config set prefix '~/.npm-global'
echo 'export PATH=~/.npm-global/bin:$PATH' >> ~/.bashrc
source ~/.bashrc

# Clear npm cache and reinstall
npm cache clean --force
rm -rf node_modules package-lock.json
npm install

# Use yarn as alternative
sudo npm install -g yarn
yarn install
```

### 3. PostgreSQL Installation Problems

**Symptoms:**
- PostgreSQL service won't start
- Connection refused errors
- Authentication failures

**Solutions:**
```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Restart PostgreSQL service
sudo systemctl restart postgresql
sudo systemctl enable postgresql

# Check PostgreSQL logs
sudo tail -f /var/log/postgresql/postgresql-*.log

# Reset PostgreSQL configuration
sudo -u postgres psql -c "ALTER USER postgres PASSWORD 'newpassword';"

# Recreate database cluster (if corrupted)
sudo systemctl stop postgresql
sudo rm -rf /var/lib/postgresql/*/main
sudo -u postgres /usr/lib/postgresql/*/bin/initdb -D /var/lib/postgresql/*/main
sudo systemctl start postgresql
```

## Database Problems

### 1. Database Connection Errors

**Symptoms:**
- "Connection refused" errors
- "Authentication failed" errors
- Timeout errors

**Diagnostic Commands:**
```bash
# Check if PostgreSQL is running
sudo systemctl status postgresql
sudo netstat -tlnp | grep 5432

# Test database connection
psql -h localhost -U seo_ai_user -d seo_ai_db

# Check PostgreSQL configuration
sudo -u postgres psql -c "SHOW config_file;"
sudo -u postgres psql -c "SELECT name, setting FROM pg_settings WHERE name IN ('listen_addresses', 'port', 'max_connections');"
```

**Solutions:**
```bash
# Fix authentication (pg_hba.conf)
sudo nano /etc/postgresql/*/main/pg_hba.conf
# Add or modify line:
# local   seo_ai_db    seo_ai_user                     md5

# Fix connection settings (postgresql.conf)
sudo nano /etc/postgresql/*/main/postgresql.conf
# Uncomment and set:
# listen_addresses = 'localhost'
# port = 5432

# Restart PostgreSQL
sudo systemctl restart postgresql

# Create user and database if missing
sudo -u postgres createuser -P seo_ai_user
sudo -u postgres createdb -O seo_ai_user seo_ai_db
```

### 2. Database Migration Issues

**Symptoms:**
- Migration scripts fail
- Schema inconsistencies
- Data corruption

**Solutions:**
```bash
# Check current database schema
psql -h localhost -U seo_ai_user -d seo_ai_db -c "\dt"

# Backup database before migration
pg_dump -h localhost -U seo_ai_user seo_ai_db > backup_$(date +%Y%m%d).sql

# Run migrations manually
cd backend
python init_sqlite_schema.py
python migrate_to_production.py

# Reset database if needed
dropdb -h localhost -U seo_ai_user seo_ai_db
createdb -h localhost -U seo_ai_user seo_ai_db
psql -h localhost -U seo_ai_user -d seo_ai_db < backup_$(date +%Y%m%d).sql
```

### 3. Database Performance Issues

**Symptoms:**
- Slow query responses
- High CPU usage
- Connection pool exhaustion

**Diagnostic Commands:**
```bash
# Check active connections
sudo -u postgres psql -c "SELECT count(*) FROM pg_stat_activity;"

# Check slow queries
sudo -u postgres psql -c "SELECT query, mean_time, calls FROM pg_stat_statements ORDER BY mean_time DESC LIMIT 10;"

# Check database size
sudo -u postgres psql -c "SELECT pg_size_pretty(pg_database_size('seo_ai_db'));"
```

**Solutions:**
```bash
# Optimize PostgreSQL configuration
sudo nano /etc/postgresql/*/main/postgresql.conf

# Add/modify these settings:
shared_buffers = 256MB
effective_cache_size = 1GB
work_mem = 4MB
maintenance_work_mem = 64MB
max_connections = 100

# Create database indexes
psql -h localhost -U seo_ai_user -d seo_ai_db -c "
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_projects_user_id ON projects(user_id);
CREATE INDEX IF NOT EXISTS idx_keywords_project_id ON keywords(project_id);
"

# Analyze and vacuum database
psql -h localhost -U seo_ai_user -d seo_ai_db -c "VACUUM ANALYZE;"
```

## Backend API Issues

### 1. Flask Application Won't Start

**Symptoms:**
- Import errors
- Port already in use
- Configuration errors

**Diagnostic Commands:**
```bash
# Check if port is in use
sudo netstat -tlnp | grep 5000
sudo lsof -i :5000

# Check Python path and imports
cd backend
python -c "import flask; print(flask.__version__)"
python -c "import app; print('App imports successfully')"

# Check environment variables
env | grep FLASK
```

**Solutions:**
```bash
# Kill process using port 5000
sudo kill -9 $(sudo lsof -t -i:5000)

# Fix Python path
export PYTHONPATH="${PYTHONPATH}:/opt/seo-ai-app/backend"

# Install missing dependencies
pip install -r requirements.txt

# Run with debug mode
cd backend
export FLASK_ENV=development
export FLASK_DEBUG=True
python app.py

# Check for syntax errors
python -m py_compile app.py
```

### 2. API Endpoints Return 500 Errors

**Symptoms:**
- Internal server errors
- Database connection errors
- Missing environment variables

**Diagnostic Commands:**
```bash
# Check application logs
tail -f /opt/seo-ai-app/logs/app.log

# Test API endpoints
curl -X GET http://localhost:5000/health
curl -X GET http://localhost:5000/api/status

# Check database connectivity from backend
cd backend
python -c "
from app import app, db
with app.app_context():
    try:
        db.engine.execute('SELECT 1')
        print('Database connection successful')
    except Exception as e:
        print(f'Database error: {e}')
"
```

**Solutions:**
```bash
# Check and fix environment variables
nano backend/.env

# Ensure these are set:
DATABASE_URL=postgresql://seo_ai_user:password@localhost:5432/seo_ai_db
FLASK_ENV=production
SECRET_KEY=your_secret_key

# Restart application with proper environment
cd backend
source venv/bin/activate
export $(cat .env | xargs)
python app.py

# Check database permissions
psql -h localhost -U seo_ai_user -d seo_ai_db -c "SELECT current_user, current_database();"
```

### 3. API Rate Limiting Issues

**Symptoms:**
- 429 Too Many Requests errors
- Legitimate requests blocked
- Rate limit not working

**Solutions:**
```bash
# Check rate limiting configuration
grep -r "rate_limit" backend/

# Adjust rate limits in code
nano backend/app.py
# Modify rate limiting decorators

# Clear rate limit cache (if using Redis)
redis-cli FLUSHDB

# Monitor rate limiting
tail -f /opt/seo-ai-app/logs/rate_limit.log
```

## Frontend Issues

### 1. React Application Won't Build

**Symptoms:**
- Build process fails
- TypeScript errors
- Missing dependencies

**Diagnostic Commands:**
```bash
# Check Node.js and npm versions
node --version
npm --version

# Check for TypeScript errors
npm run type-check

# Check for linting errors
npm run lint
```

**Solutions:**
```bash
# Clear cache and reinstall dependencies
rm -rf node_modules package-lock.json
npm cache clean --force
npm install

# Fix TypeScript errors
npm run type-check --fix

# Update dependencies
npm update

# Build with verbose output
npm run build -- --verbose

# Use legacy peer deps if needed
npm install --legacy-peer-deps
```

### 2. Frontend Not Loading in Browser

**Symptoms:**
- Blank page
- JavaScript errors in console
- 404 errors for assets

**Diagnostic Commands:**
```bash
# Check if development server is running
curl http://localhost:3000

# Check build output
ls -la dist/

# Check nginx configuration
sudo nginx -t
sudo systemctl status nginx
```

**Solutions:**
```bash
# Restart development server
npm run dev

# Check nginx configuration
sudo nano /etc/nginx/sites-available/seo-ai-app

# Ensure correct root directory:
root /opt/seo-ai-app/dist;

# Reload nginx
sudo systemctl reload nginx

# Check file permissions
sudo chown -R www-data:www-data /opt/seo-ai-app/dist
sudo chmod -R 755 /opt/seo-ai-app/dist
```

### 3. API Calls Failing from Frontend

**Symptoms:**
- CORS errors
- Network errors
- Authentication failures

**Solutions:**
```bash
# Check CORS configuration in backend
nano backend/app.py

# Ensure CORS is properly configured:
from flask_cors import CORS
CORS(app, origins=['http://localhost:3000', 'https://yourdomain.com'])

# Check API base URL in frontend
nano src/config/api.ts

# Update proxy configuration in vite.config.ts
nano vite.config.ts

# Add proxy configuration:
export default defineConfig({
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, '')
      }
    }
  }
})
```

## SSL/HTTPS Problems

### 1. SSL Certificate Issues

**Symptoms:**
- Certificate expired
- Certificate not trusted
- Mixed content warnings

**Diagnostic Commands:**
```bash
# Check certificate expiration
openssl x509 -in /etc/letsencrypt/live/yourdomain.com/fullchain.pem -noout -dates

# Test SSL configuration
curl -I https://yourdomain.com
openssl s_client -connect yourdomain.com:443 -servername yourdomain.com

# Check certificate chain
openssl verify -CAfile /etc/ssl/certs/ca-certificates.crt /etc/letsencrypt/live/yourdomain.com/fullchain.pem
```

**Solutions:**
```bash
# Renew Let's Encrypt certificate
sudo certbot renew --dry-run
sudo certbot renew

# Fix certificate permissions
sudo chmod 644 /etc/letsencrypt/live/yourdomain.com/fullchain.pem
sudo chmod 600 /etc/letsencrypt/live/yourdomain.com/privkey.pem

# Update nginx SSL configuration
sudo nano /etc/nginx/sites-available/seo-ai-app

# Ensure correct SSL paths:
ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

# Test and reload nginx
sudo nginx -t
sudo systemctl reload nginx
```

### 2. Mixed Content Errors

**Symptoms:**
- HTTPS page loading HTTP resources
- Browser security warnings
- Broken functionality

**Solutions:**
```bash
# Update all HTTP URLs to HTTPS in code
grep -r "http://" src/
sed -i 's/http:\/\//https:\/\//g' src/**/*.ts src/**/*.tsx

# Add Content Security Policy header
nano /etc/nginx/sites-available/seo-ai-app

# Add to server block:
add_header Content-Security-Policy "upgrade-insecure-requests" always;

# Update API base URL
nano src/config/api.ts
# Change to: const API_BASE_URL = 'https://yourdomain.com/api';
```

## Performance Issues

### 1. Slow Page Load Times

**Symptoms:**
- High Time to First Byte (TTFB)
- Large bundle sizes
- Slow API responses

**Diagnostic Commands:**
```bash
# Check bundle size
npm run build
ls -lh dist/assets/

# Analyze bundle
npm install -g webpack-bundle-analyzer
npx webpack-bundle-analyzer dist/assets/

# Check server response times
curl -w "@curl-format.txt" -o /dev/null -s https://yourdomain.com/
```

**Solutions:**
```bash
# Enable gzip compression in nginx
sudo nano /etc/nginx/sites-available/seo-ai-app

# Add to server block:
gzip on;
gzip_vary on;
gzip_min_length 1024;
gzip_types text/plain text/css text/xml text/javascript application/javascript application/xml+rss application/json;

# Implement code splitting in React
nano src/App.tsx

# Use React.lazy for route-based splitting:
const Dashboard = React.lazy(() => import('./components/Dashboard'));

# Add caching headers
add_header Cache-Control "public, max-age=31536000" always;

# Optimize images
sudo apt install -y imagemagick
find dist/ -name "*.png" -exec convert {} -quality 85 {} \;
```

### 2. High Memory Usage

**Symptoms:**
- Server running out of memory
- Application crashes
- Slow performance

**Diagnostic Commands:**
```bash
# Check memory usage
free -h
ps aux --sort=-%mem | head -10

# Check application memory usage
ps aux | grep python
ps aux | grep node

# Monitor memory over time
vmstat 5
```

**Solutions:**
```bash
# Increase swap space
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab

# Optimize Python memory usage
nano backend/app.py

# Add memory optimization:
import gc
gc.set_threshold(700, 10, 10)

# Limit worker processes
nano backend/gunicorn.conf.py

# Set appropriate worker count:
workers = 2
worker_class = "sync"
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 100
```

## Docker-Specific Issues

### 1. Container Won't Start

**Symptoms:**
- Container exits immediately
- Build failures
- Port conflicts

**Diagnostic Commands:**
```bash
# Check container status
docker-compose ps
docker logs seo_ai_backend
docker logs seo_ai_frontend

# Check container resources
docker stats

# Inspect container configuration
docker inspect seo_ai_backend
```

**Solutions:**
```bash
# Rebuild containers
docker-compose down
docker-compose build --no-cache
docker-compose up -d

# Check port conflicts
sudo netstat -tlnp | grep :80
sudo netstat -tlnp | grep :5000

# Fix volume permissions
sudo chown -R 1000:1000 ./backend
sudo chown -R 1000:1000 ./

# Check Docker daemon
sudo systemctl status docker
sudo systemctl restart docker
```

### 2. Database Container Issues

**Symptoms:**
- PostgreSQL container won't start
- Data persistence issues
- Connection refused

**Solutions:**
```bash
# Check PostgreSQL container logs
docker logs seo_ai_postgres

# Reset PostgreSQL data
docker-compose down
docker volume rm seo-ai-app_postgres_data
docker-compose up -d postgres

# Fix PostgreSQL initialization
docker-compose exec postgres psql -U seo_ai_user -d seo_ai_db -c "SELECT version();"

# Backup and restore data
docker exec seo_ai_postgres pg_dump -U seo_ai_user seo_ai_db > backup.sql
docker exec -i seo_ai_postgres psql -U seo_ai_user -d seo_ai_db < backup.sql
```

## Monitoring & Logging

### 1. Log Files Not Generated

**Symptoms:**
- Missing log files
- Empty log files
- Permission errors

**Solutions:**
```bash
# Create log directories
sudo mkdir -p /opt/seo-ai-app/logs
sudo chown -R $USER:$USER /opt/seo-ai-app/logs
sudo chmod 755 /opt/seo-ai-app/logs

# Configure log rotation
sudo nano /etc/logrotate.d/seo-ai-app

# Add configuration:
/opt/seo-ai-app/logs/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 644 seo-ai seo-ai
}

# Test log rotation
sudo logrotate -d /etc/logrotate.d/seo-ai-app
```

### 2. Monitoring Alerts Not Working

**Symptoms:**
- No alerts received
- False positive alerts
- Monitoring service down

**Solutions:**
```bash
# Check monitoring service status
sudo systemctl status prometheus
sudo systemctl status grafana-server

# Restart monitoring services
sudo systemctl restart prometheus
sudo systemctl restart grafana-server

# Check alert manager configuration
sudo nano /etc/prometheus/alertmanager.yml

# Test alert rules
promtool check rules /etc/prometheus/alert.rules.yml
```

## Security Issues

### 1. Unauthorized Access

**Symptoms:**
- Suspicious login attempts
- Unusual traffic patterns
- Security alerts

**Immediate Actions:**
```bash
# Check active sessions
who
last

# Check failed login attempts
sudo grep "Failed password" /var/log/auth.log

# Block suspicious IPs
sudo ufw deny from <suspicious_ip>

# Change passwords immediately
sudo passwd seo-ai
sudo -u postgres psql -c "ALTER USER seo_ai_user PASSWORD 'new_secure_password';"
```

### 2. SSL/TLS Vulnerabilities

**Symptoms:**
- SSL security warnings
- Weak cipher suites
- Protocol vulnerabilities

**Solutions:**
```bash
# Update SSL configuration
sudo nano /etc/nginx/sites-available/seo-ai-app

# Use strong SSL configuration:
ssl_protocols TLSv1.2 TLSv1.3;
ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384;
ssl_prefer_server_ciphers off;

# Test SSL configuration
sudo nginx -t
sudo systemctl reload nginx

# Check SSL rating
curl -s "https://api.ssllabs.com/api/v3/analyze?host=yourdomain.com"
```

## Emergency Procedures

### 1. Application Down - Quick Recovery

**Immediate Steps:**
```bash
# 1. Check service status
sudo systemctl status nginx
sudo systemctl status postgresql
pm2 status

# 2. Restart services
sudo systemctl restart nginx
sudo systemctl restart postgresql
pm2 restart all

# 3. Check logs for errors
tail -f /opt/seo-ai-app/logs/app.log
tail -f /var/log/nginx/error.log

# 4. Verify application is responding
curl -I https://yourdomain.com/
curl https://yourdomain.com/api/health
```

### 2. Database Corruption Recovery

**Emergency Steps:**
```bash
# 1. Stop application
pm2 stop all
sudo systemctl stop nginx

# 2. Backup current state
pg_dump -h localhost -U seo_ai_user seo_ai_db > emergency_backup_$(date +%Y%m%d_%H%M%S).sql

# 3. Restore from latest backup
psql -h localhost -U seo_ai_user -d seo_ai_db < /opt/seo-ai-app/backups/latest_backup.sql

# 4. Restart services
sudo systemctl start nginx
pm2 start all

# 5. Verify functionality
curl https://yourdomain.com/api/health
```

### 3. Security Breach Response

**Immediate Actions:**
```bash
# 1. Isolate the system
sudo ufw --force reset
sudo ufw default deny incoming
sudo ufw default deny outgoing
sudo ufw allow ssh
sudo ufw enable

# 2. Change all passwords
sudo passwd root
sudo passwd seo-ai
sudo -u postgres psql -c "ALTER USER postgres PASSWORD 'new_password';"

# 3. Check for malicious files
sudo find /opt/seo-ai-app -name "*.php" -o -name "*.jsp" -o -name "*.asp"
sudo find /opt/seo-ai-app -type f -newer /tmp/reference_file

# 4. Review logs
sudo grep -i "attack\|hack\|exploit" /var/log/auth.log
sudo grep -i "POST\|PUT\|DELETE" /var/log/nginx/access.log

# 5. Update and patch system
sudo apt update && sudo apt upgrade -y
```

## Getting Help

### Log Collection for Support
```bash
# Create support bundle
mkdir -p /tmp/seo-ai-support
cp /opt/seo-ai-app/logs/*.log /tmp/seo-ai-support/
cp /var/log/nginx/*.log /tmp/seo-ai-support/
cp /var/log/postgresql/*.log /tmp/seo-ai-support/
docker logs seo_ai_backend > /tmp/seo-ai-support/docker-backend.log 2>&1
docker logs seo_ai_frontend > /tmp/seo-ai-support/docker-frontend.log 2>&1
tar -czf seo-ai-support-$(date +%Y%m%d_%H%M%S).tar.gz -C /tmp seo-ai-support/
```

### System Information Collection
```bash
# Collect system information
echo "=== System Information ===" > system-info.txt
uname -a >> system-info.txt
lsb_release -a >> system-info.txt
free -h >> system-info.txt
df -h >> system-info.txt
docker --version >> system-info.txt
docker-compose --version >> system-info.txt
nginx -v >> system-info.txt 2>&1
python3 --version >> system-info.txt
node --version >> system-info.txt
npm --version >> system-info.txt
```

Remember to always backup your data before attempting any major fixes, and test solutions in a staging environment when possible.