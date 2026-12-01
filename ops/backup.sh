#!/bin/sh
# Nightly Postgres backup: compressed custom-format dump, kept for KEEP_DAYS days.
# Restore with ops/restore.sh. Copy ./backups off the machine (S3, R2) for real disaster recovery.
set -eu
STAMP=$(date -u +%Y%m%dT%H%M%SZ)
FILE="/backups/tarmeem-$STAMP.dump"
pg_dump -h db -U tarmeem -d tarmeem --format=custom --compress=9 --file="$FILE.part"
mv "$FILE.part" "$FILE"
pg_restore --list "$FILE" > /dev/null   # prove the dump is readable before trusting it
find /backups -name 'tarmeem-*.dump' -mtime +"${KEEP_DAYS:-14}" -delete
echo "backup ok: $FILE ($(du -h "$FILE" | cut -f1))"
