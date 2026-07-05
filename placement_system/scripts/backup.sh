#!/bin/bash

# Database Backup Script
# Run daily via cron: 0 2 * * * /path/to/backup.sh

# Configuration
BACKUP_DIR="./backups"
DB_NAME="placement_db"
DB_USER="placement_user"
RETENTION_DAYS=30

# Create backup directory if not exists
mkdir -p $BACKUP_DIR

# Generate timestamp
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="$BACKUP_DIR/db_backup_$TIMESTAMP.sql"

# Create backup
echo "Starting database backup..."
pg_dump -U $DB_USER -d $DB_NAME > $BACKUP_FILE

# Compress backup
gzip $BACKUP_FILE
echo "Backup created: ${BACKUP_FILE}.gz"

# Remove old backups
find $BACKUP_DIR -name "db_backup_*.sql.gz" -mtime +$RETENTION_DAYS -delete
echo "Old backups cleaned up (older than $RETENTION_DAYS days)"

# Optional: Upload to cloud storage
# aws s3 cp ${BACKUP_FILE}.gz s3://your-bucket/backups/

echo "Backup completed successfully!"
