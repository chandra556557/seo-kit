#!/bin/bash

# SEO AI Application Database Backup Script
# This script creates automated backups of the production database

# Configuration
APP_DIR="/opt/seo-ai-app"
BACKUP_DIR="/opt/seo-ai-app/backups"
DB_NAME="seo_ai_db"
DB_USER="seo_ai_user"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
RETENTION_DAYS=30

# Create backup directory if it doesn't exist
mkdir -p "$BACKUP_DIR"

# Function to log messages
log_message() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" | tee -a "$BACKUP_DIR/backup.log"
}

# Function to backup PostgreSQL database
backup_postgresql() {
    log_message "Starting PostgreSQL backup..."
    
    BACKUP_FILE="$BACKUP_DIR/postgresql_${DB_NAME}_${TIMESTAMP}.sql"
    
    # Create database dump
    pg_dump -h localhost -U "$DB_USER" -d "$DB_NAME" > "$BACKUP_FILE"
    
    if [ $? -eq 0 ]; then
        # Compress the backup
        gzip "$BACKUP_FILE"
        log_message "PostgreSQL backup completed: ${BACKUP_FILE}.gz"
        
        # Create a latest symlink
        ln -sf "${BACKUP_FILE}.gz" "$BACKUP_DIR/latest_postgresql_backup.sql.gz"
        
        return 0
    else
        log_message "ERROR: PostgreSQL backup failed"
        return 1
    fi
}

# Function to backup MySQL database
backup_mysql() {
    log_message "Starting MySQL backup..."
    
    BACKUP_FILE="$BACKUP_DIR/mysql_${DB_NAME}_${TIMESTAMP}.sql"
    
    # Create database dump
    mysqldump -u "$DB_USER" -p"$DB_PASSWORD" "$DB_NAME" > "$BACKUP_FILE"
    
    if [ $? -eq 0 ]; then
        # Compress the backup
        gzip "$BACKUP_FILE"
        log_message "MySQL backup completed: ${BACKUP_FILE}.gz"
        
        # Create a latest symlink
        ln -sf "${BACKUP_FILE}.gz" "$BACKUP_DIR/latest_mysql_backup.sql.gz"
        
        return 0
    else
        log_message "ERROR: MySQL backup failed"
        return 1
    fi
}

# Function to backup SQLite databases
backup_sqlite() {
    log_message "Starting SQLite backup..."
    
    cd "$APP_DIR/backend"
    
    for db_file in *.db; do
        if [ -f "$db_file" ]; then
            BACKUP_FILE="$BACKUP_DIR/sqlite_${db_file}_${TIMESTAMP}.backup"
            
            # Create SQLite backup
            sqlite3 "$db_file" ".backup '$BACKUP_FILE'"
            
            if [ $? -eq 0 ]; then
                # Compress the backup
                gzip "$BACKUP_FILE"
                log_message "SQLite backup completed: ${BACKUP_FILE}.gz"
            else
                log_message "ERROR: SQLite backup failed for $db_file"
            fi
        fi
    done
}

# Function to backup AI models and data
backup_ai_assets() {
    log_message "Starting AI assets backup..."
    
    AI_BACKUP_FILE="$BACKUP_DIR/ai_assets_${TIMESTAMP}.tar.gz"
    
    cd "$APP_DIR/backend"
    
    # Create compressed archive of AI models and data
    tar -czf "$AI_BACKUP_FILE" ai_models/ ai_data/ 2>/dev/null
    
    if [ $? -eq 0 ]; then
        log_message "AI assets backup completed: $AI_BACKUP_FILE"
        
        # Create a latest symlink
        ln -sf "$AI_BACKUP_FILE" "$BACKUP_DIR/latest_ai_assets_backup.tar.gz"
    else
        log_message "WARNING: AI assets backup had issues (some files may not exist)"
    fi
}

# Function to clean old backups
cleanup_old_backups() {
    log_message "Cleaning up backups older than $RETENTION_DAYS days..."
    
    find "$BACKUP_DIR" -name "*.gz" -type f -mtime +$RETENTION_DAYS -delete
    find "$BACKUP_DIR" -name "*.sql" -type f -mtime +$RETENTION_DAYS -delete
    find "$BACKUP_DIR" -name "*.backup" -type f -mtime +$RETENTION_DAYS -delete
    
    log_message "Cleanup completed"
}

# Function to send backup notification
send_notification() {
    local status=$1
    local message=$2
    
    # You can customize this to send notifications via email, Slack, etc.
    if command -v mail >/dev/null 2>&1; then
        echo "$message" | mail -s "SEO AI Backup $status" admin@yourdomain.com
    fi
    
    log_message "Notification sent: $status - $message"
}

# Function to check disk space
check_disk_space() {
    AVAILABLE_SPACE=$(df "$BACKUP_DIR" | awk 'NR==2 {print $4}')
    REQUIRED_SPACE=1048576  # 1GB in KB
    
    if [ "$AVAILABLE_SPACE" -lt "$REQUIRED_SPACE" ]; then
        log_message "WARNING: Low disk space. Available: ${AVAILABLE_SPACE}KB, Required: ${REQUIRED_SPACE}KB"
        return 1
    fi
    
    return 0
}

# Main backup function
main() {
    log_message "=== Starting SEO AI Database Backup ==="
    
    # Check disk space
    if ! check_disk_space; then
        send_notification "FAILED" "Backup failed due to insufficient disk space"
        exit 1
    fi
    
    # Determine database type from environment or config
    if [ -f "$APP_DIR/backend/.env.production" ]; then
        DB_TYPE=$(grep "DATABASE_TYPE" "$APP_DIR/backend/.env.production" | cut -d'=' -f2)
        DB_PASSWORD=$(grep "DATABASE_PASSWORD" "$APP_DIR/backend/.env.production" | cut -d'=' -f2)
    else
        DB_TYPE="sqlite"  # Default to SQLite
    fi
    
    BACKUP_SUCCESS=true
    
    # Perform database backup based on type
    case "$DB_TYPE" in
        "postgresql")
            if ! backup_postgresql; then
                BACKUP_SUCCESS=false
            fi
            ;;
        "mysql")
            if ! backup_mysql; then
                BACKUP_SUCCESS=false
            fi
            ;;
        *)
            backup_sqlite
            ;;
    esac
    
    # Backup AI assets
    backup_ai_assets
    
    # Clean up old backups
    cleanup_old_backups
    
    # Send notification
    if [ "$BACKUP_SUCCESS" = true ]; then
        log_message "=== Backup completed successfully ==="
        send_notification "SUCCESS" "SEO AI database backup completed successfully at $(date)"
    else
        log_message "=== Backup completed with errors ==="
        send_notification "FAILED" "SEO AI database backup failed at $(date). Check logs for details."
        exit 1
    fi
}

# Check if script is run as root or with proper permissions
if [ "$EUID" -eq 0 ]; then
    log_message "WARNING: Running as root. Consider using a dedicated backup user."
fi

# Run main function
main "$@"