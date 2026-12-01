#!/bin/sh
# Restore a backup into the running database. DESTROYS current data.
#   ./ops/restore.sh backups/tarmeem-20261201T030000Z.dump
set -eu
[ -f "${1:-}" ] || { echo "usage: $0 path/to/backup.dump"; exit 1; }
printf "This replaces ALL data in the tarmeem database with %s. Type 'restore' to continue: " "$1"
read -r answer
[ "$answer" = "restore" ] || { echo "Cancelled."; exit 1; }
docker compose stop web worker
docker compose exec -T db pg_restore -U tarmeem -d tarmeem --clean --if-exists --no-owner < "$1"
docker compose start web worker
echo "Restore finished. Check https://<your-domain>/ready/"
