#!/bin/sh
set -e

BACKUP_DIR=/backups
DB_PATH=/data/tickets_database.db
MAX_BACKUPS=4
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="${BACKUP_DIR}/tickets_${TIMESTAMP}.db"

mkdir -p "$BACKUP_DIR"

if [ ! -f "$DB_PATH" ]; then
    echo "[$(date)] ERREUR: base de données introuvable: $DB_PATH"
    exit 1
fi

# Hot backup SQLite (safe même si la DB est ouverte en écriture)
sqlite3 "$DB_PATH" ".backup '${BACKUP_FILE}'"
echo "[$(date)] Backup créé: tickets_${TIMESTAMP}.db"

# Rotation : supprimer les backups au-delà des MAX_BACKUPS derniers
BACKUPS_TO_DELETE=$(ls -t "${BACKUP_DIR}"/tickets_*.db 2>/dev/null | tail -n +$((MAX_BACKUPS + 1)))
if [ -n "$BACKUPS_TO_DELETE" ]; then
    echo "$BACKUPS_TO_DELETE" | xargs rm -f
    echo "[$(date)] Rotation: anciens backups supprimés, conservé ${MAX_BACKUPS} fichiers"
else
    echo "[$(date)] Rotation: rien à supprimer (${MAX_BACKUPS} backups max non atteint)"
fi
