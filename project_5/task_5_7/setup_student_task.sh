#!/bin/bash
# setup_student_task.sh — вторая база для самостоятельных заданий
POSTGRES_USER=student
POSTGRES_PASSWORD=student
POSTGRES_DB=student_task

sudo -u postgres psql -tAc "SELECT 1 FROM pg_roles WHERE rolname = '$POSTGRES_USER'" | grep -q 1 \
  || sudo -u postgres psql -qc "CREATE USER $POSTGRES_USER WITH PASSWORD '$POSTGRES_PASSWORD';"
sudo -u postgres psql -tAc "SELECT 1 FROM pg_database WHERE datname = '$POSTGRES_DB'" | grep -q 1 \
  || sudo -u postgres createdb -O "$POSTGRES_USER" "$POSTGRES_DB"
pg_isready -h localhost -p 5432 -d "$POSTGRES_DB"
