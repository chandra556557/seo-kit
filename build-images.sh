#!/bin/bash

# SEO AI Application - Docker Image Build Script
# This script builds and optionally pushes Docker images for the SEO AI application

set -e  # Exit on any error

# Configuration
APP_NAME="seo-ai"
VERSION=${1:-"latest"}
REGISTRY=${DOCKER_REGISTRY:-""}
PUSH_IMAGES=${2:-"false"}

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Helper functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to build image
build_image() {
    local service=$1
    local context=$2
    local dockerfile=$3
    local image_name="${APP_NAME}-${service}:${VERSION}"
    
    if [ -n "$REGISTRY" ]; then
        image_name="${REGISTRY}/${image_name}"
    fi
    
    log_info "Building ${service} image: ${image_name}"
    
    if docker build -t "${image_name}" -f "${dockerfile}" "${context}"; then
        log_success "Successfully built ${service} image"
        echo "${image_name}" >> .built_images
    else
        log_error "Failed to build ${service} image"
        exit 1
    fi
}

# Function to push image
push_image() {
    local image_name=$1
    
    log_info "Pushing image: ${image_name}"
    
    if docker push "${image_name}"; then
        log_success "Successfully pushed ${image_name}"
    else
        log_error "Failed to push ${image_name}"
        exit 1
    fi
}

# Main execution
main() {
    log_info "Starting Docker image build process..."
    log_info "Version: ${VERSION}"
    log_info "Registry: ${REGISTRY:-"local"}"
    log_info "Push images: ${PUSH_IMAGES}"
    
    # Clean up previous build list
    rm -f .built_images
    
    # Check if Docker is running
    if ! docker info > /dev/null 2>&1; then
        log_error "Docker is not running. Please start Docker and try again."
        exit 1
    fi
    
    # Build backend image
    log_info "Building backend image..."
    build_image "backend" "./backend" "./backend/Dockerfile"
    
    # Build frontend image
    log_info "Building frontend image..."
    build_image "frontend" "." "./Dockerfile"
    
    # Push images if requested
    if [ "$PUSH_IMAGES" = "true" ]; then
        if [ -z "$REGISTRY" ]; then
            log_error "Registry not specified. Set DOCKER_REGISTRY environment variable or provide registry URL."
            exit 1
        fi
        
        log_info "Pushing images to registry..."
        
        while IFS= read -r image_name; do
            push_image "$image_name"
        done < .built_images
    fi
    
    # Display built images
    log_success "Build process completed successfully!"
    log_info "Built images:"
    while IFS= read -r image_name; do
        echo "  - ${image_name}"
    done < .built_images
    
    # Clean up
    rm -f .built_images
    
    if [ "$PUSH_IMAGES" = "false" ]; then
        log_info "To push images to a registry, run:"
        log_info "  DOCKER_REGISTRY=your-registry.com ./build-images.sh ${VERSION} true"
    fi
    
    log_info "To run the application, use:"
    log_info "  docker-compose -f docker-compose.prod.yml up -d"
}

# Help function
show_help() {
    echo "Usage: $0 [VERSION] [PUSH]"
    echo ""
    echo "Arguments:"
    echo "  VERSION    Docker image version tag (default: latest)"
    echo "  PUSH       Whether to push images to registry (true/false, default: false)"
    echo ""
    echo "Environment Variables:"
    echo "  DOCKER_REGISTRY    Docker registry URL (required for pushing)"
    echo ""
    echo "Examples:"
    echo "  $0                           # Build with 'latest' tag, don't push"
    echo "  $0 v1.0.0                    # Build with 'v1.0.0' tag, don't push"
    echo "  $0 v1.0.0 true               # Build with 'v1.0.0' tag and push"
    echo "  DOCKER_REGISTRY=docker.io/myuser $0 v1.0.0 true"
}

# Check for help flag
if [ "$1" = "-h" ] || [ "$1" = "--help" ]; then
    show_help
    exit 0
fi

# Run main function
main