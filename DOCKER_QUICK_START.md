# SEO AI Application - Docker Quick Start Guide

This guide shows you how to quickly deploy the SEO AI application using pre-built Docker images.

## Prerequisites

- Docker Engine 20.10+ installed
- Docker Compose 2.0+ installed
- At least 4GB RAM available
- At least 10GB disk space

## Quick Deployment

### Option 1: Using Pre-built Images (Recommended)

If the images are available on a Docker registry:

```bash
# Create a directory for the application
mkdir seo-ai-app && cd seo-ai-app

# Download the production docker-compose file
curl -O https://raw.githubusercontent.com/your-repo/seo-ai/main/docker-compose.prod.yml

# Create required directories
mkdir -p logs ai_data ai_models

# Start the application
docker-compose -f docker-compose.prod.yml up -d
```

### Option 2: Build Images Locally

If you have the source code:

```bash
# Clone or download the repository
git clone <repository-url>
cd seo-ai

# Build images (Linux/Mac)
chmod +x build-images.sh
./build-images.sh

# Build images (Windows)
build-images.bat

# Start the application
docker-compose -f docker-compose.prod.yml up -d
```

## Access the Application

Once deployed, access the application at:

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:5000
- **Database**: localhost:5432 (PostgreSQL)
- **Redis Cache**: localhost:6379

## Environment Configuration

Create a `.env` file in your deployment directory to customize settings:

```env
# Database Configuration
POSTGRES_DB=seo_ai_db
POSTGRES_USER=seo_ai_user
POSTGRES_PASSWORD=your_secure_password_here

# Application Configuration
FLASK_ENV=production
DATABASE_URL=postgresql://seo_ai_user:your_secure_password_here@postgres:5432/seo_ai_db
REDIS_URL=redis://redis:6379/0

# Optional: Custom ports
FRONTEND_PORT=3000
BACKEND_PORT=5000
POSTGRES_PORT=5432
REDIS_PORT=6379
```

## Management Commands

### Start the application
```bash
docker-compose -f docker-compose.prod.yml up -d
```

### Stop the application
```bash
docker-compose -f docker-compose.prod.yml down
```

### View logs
```bash
# All services
docker-compose -f docker-compose.prod.yml logs -f

# Specific service
docker-compose -f docker-compose.prod.yml logs -f backend
docker-compose -f docker-compose.prod.yml logs -f frontend
```

### Check service status
```bash
docker-compose -f docker-compose.prod.yml ps
```

### Update application
```bash
# Pull latest images
docker-compose -f docker-compose.prod.yml pull

# Restart with new images
docker-compose -f docker-compose.prod.yml up -d
```

## Data Persistence

The following data is persisted in Docker volumes:

- **postgres_data**: Database files
- **redis_data**: Cache data
- **./logs**: Application logs
- **./ai_data**: AI training data
- **./ai_models**: AI model files

## Health Checks

The application includes built-in health checks:

```bash
# Check backend health
curl http://localhost:5000/health

# Check frontend health
curl http://localhost:3000/health
```

## Scaling

Scale individual services as needed:

```bash
# Scale backend to 3 instances
docker-compose -f docker-compose.prod.yml up -d --scale backend=3

# Scale with load balancer (requires additional configuration)
docker-compose -f docker-compose.prod.yml up -d --scale backend=3 --scale frontend=2
```

## Backup and Restore

### Database Backup
```bash
# Create backup
docker exec seo_ai_postgres pg_dump -U seo_ai_user seo_ai_db > backup.sql

# Restore backup
docker exec -i seo_ai_postgres psql -U seo_ai_user seo_ai_db < backup.sql
```

### Volume Backup
```bash
# Backup all volumes
docker run --rm -v seo-ai_postgres_data:/data -v $(pwd):/backup alpine tar czf /backup/postgres_backup.tar.gz -C /data .
docker run --rm -v seo-ai_redis_data:/data -v $(pwd):/backup alpine tar czf /backup/redis_backup.tar.gz -C /data .
```

## Troubleshooting

### Common Issues

1. **Port conflicts**: Change ports in docker-compose.prod.yml
2. **Memory issues**: Ensure at least 4GB RAM available
3. **Permission issues**: Check file permissions for mounted volumes

### Debug Mode

Run with debug logging:

```bash
# Enable debug logs
docker-compose -f docker-compose.prod.yml logs -f --tail=100

# Run single service for debugging
docker-compose -f docker-compose.prod.yml run --rm backend bash
```

### Reset Everything

```bash
# Stop and remove everything
docker-compose -f docker-compose.prod.yml down -v

# Remove images (optional)
docker rmi seo-ai-backend:latest seo-ai-frontend:latest

# Start fresh
docker-compose -f docker-compose.prod.yml up -d
```

## Production Considerations

For production deployment:

1. **Use HTTPS**: Set up reverse proxy (nginx/traefik) with SSL
2. **Secure passwords**: Use strong, unique passwords
3. **Resource limits**: Set memory and CPU limits in docker-compose
4. **Monitoring**: Add monitoring stack (Prometheus, Grafana)
5. **Backups**: Implement automated backup strategy
6. **Updates**: Plan for zero-downtime updates

## Support

For issues and questions:

1. Check the logs: `docker-compose logs -f`
2. Verify health checks: `curl http://localhost:5000/health`
3. Review the full deployment guide: `DOCKER_DEPLOYMENT_GUIDE.md`
4. Check troubleshooting guide: `TROUBLESHOOTING_GUIDE.md`

## Image Registry Setup

To push images to a registry for easy distribution:

```bash
# Tag images for registry
docker tag seo-ai-backend:latest your-registry.com/seo-ai-backend:latest
docker tag seo-ai-frontend:latest your-registry.com/seo-ai-frontend:latest

# Push to registry
docker push your-registry.com/seo-ai-backend:latest
docker push your-registry.com/seo-ai-frontend:latest

# Or use the build script
DOCKER_REGISTRY=your-registry.com ./build-images.sh latest true
```

Then users can deploy with:

```bash
# Update docker-compose.prod.yml to use registry images
# Replace image names with: your-registry.com/seo-ai-backend:latest

docker-compose -f docker-compose.prod.yml pull
docker-compose -f docker-compose.prod.yml up -d
```