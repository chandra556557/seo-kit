@echo off
REM SEO AI Application - Docker Image Build Script (Windows)
REM This script builds and optionally pushes Docker images for the SEO AI application

setlocal enabledelayedexpansion

REM Configuration
set APP_NAME=seo-ai
set VERSION=%1
if "%VERSION%"=="" set VERSION=latest
set PUSH_IMAGES=%2
if "%PUSH_IMAGES%"=="" set PUSH_IMAGES=false

REM Colors (limited in Windows CMD)
set INFO=[INFO]
set SUCCESS=[SUCCESS]
set WARNING=[WARNING]
set ERROR=[ERROR]

echo %INFO% Starting Docker image build process...
echo %INFO% Version: %VERSION%
echo %INFO% Registry: %DOCKER_REGISTRY%
echo %INFO% Push images: %PUSH_IMAGES%

REM Check if Docker is running
docker info >nul 2>&1
if errorlevel 1 (
    echo %ERROR% Docker is not running. Please start Docker and try again.
    exit /b 1
)

REM Clean up previous build list
if exist .built_images del .built_images

REM Build backend image
echo %INFO% Building backend image...
set BACKEND_IMAGE=%APP_NAME%-backend:%VERSION%
if not "%DOCKER_REGISTRY%"=="" set BACKEND_IMAGE=%DOCKER_REGISTRY%/%BACKEND_IMAGE%

docker build -t "%BACKEND_IMAGE%" -f "./backend/Dockerfile" "./backend"
if errorlevel 1 (
    echo %ERROR% Failed to build backend image
    exit /b 1
)
echo %SUCCESS% Successfully built backend image
echo %BACKEND_IMAGE% >> .built_images

REM Build frontend image
echo %INFO% Building frontend image...
set FRONTEND_IMAGE=%APP_NAME%-frontend:%VERSION%
if not "%DOCKER_REGISTRY%"=="" set FRONTEND_IMAGE=%DOCKER_REGISTRY%/%FRONTEND_IMAGE%

docker build -t "%FRONTEND_IMAGE%" -f "./Dockerfile" "."
if errorlevel 1 (
    echo %ERROR% Failed to build frontend image
    exit /b 1
)
echo %SUCCESS% Successfully built frontend image
echo %FRONTEND_IMAGE% >> .built_images

REM Push images if requested
if "%PUSH_IMAGES%"=="true" (
    if "%DOCKER_REGISTRY%"=="" (
        echo %ERROR% Registry not specified. Set DOCKER_REGISTRY environment variable.
        exit /b 1
    )
    
    echo %INFO% Pushing images to registry...
    
    for /f "tokens=*" %%i in (.built_images) do (
        echo %INFO% Pushing image: %%i
        docker push "%%i"
        if errorlevel 1 (
            echo %ERROR% Failed to push %%i
            exit /b 1
        )
        echo %SUCCESS% Successfully pushed %%i
    )
)

REM Display built images
echo %SUCCESS% Build process completed successfully!
echo %INFO% Built images:
for /f "tokens=*" %%i in (.built_images) do (
    echo   - %%i
)

REM Clean up
del .built_images

if "%PUSH_IMAGES%"=="false" (
    echo %INFO% To push images to a registry, run:
    echo %INFO%   set DOCKER_REGISTRY=your-registry.com ^&^& build-images.bat %VERSION% true
)

echo %INFO% To run the application, use:
echo %INFO%   docker-compose -f docker-compose.prod.yml up -d

goto :eof

:help
echo Usage: %0 [VERSION] [PUSH]
echo.
echo Arguments:
echo   VERSION    Docker image version tag (default: latest)
echo   PUSH       Whether to push images to registry (true/false, default: false)
echo.
echo Environment Variables:
echo   DOCKER_REGISTRY    Docker registry URL (required for pushing)
echo.
echo Examples:
echo   %0                           # Build with 'latest' tag, don't push
echo   %0 v1.0.0                    # Build with 'v1.0.0' tag, don't push
echo   %0 v1.0.0 true               # Build with 'v1.0.0' tag and push
echo   set DOCKER_REGISTRY=docker.io/myuser ^&^& %0 v1.0.0 true
goto :eof