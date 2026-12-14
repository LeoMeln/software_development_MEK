#!/bin/bash
# setup_db.sh — «docker-compose.yml» для Colab: описание учебной базы testdb

# environment: данные для подключения
POSTGRES_USER=postgres
POSTGRES_PASSWORD=example
POSTGRES_DB=testdb

# image: устанавливаем PostgreSQL, если его ещё нет на машине
if [ ! -d /usr/lib/postgresql ]; then
  echo "Устанавливаю PostgreSQL..."
  apt-get -qq update > /dev/null 2>&1
  DEBIAN_FRONTEND=noninteractive apt-get -qq install -y postgresql > /dev/null
fi

# up -d: запускаем сервер
service postgresql start

# пароль пользователя и база данных
sudo -u postgres psql -qc "ALTER USER $POSTGRES_USER PASSWORD '$POSTGRES_PASSWORD';"
sudo -u postgres psql -tAc "SELECT 1 FROM pg_database WHERE datname = '$POSTGRES_DB'" | grep -q 1 \
  || sudo -u postgres createdb -O "$POSTGRES_USER" "$POSTGRES_DB"

# healthcheck: сервер принимает подключения?
pg_isready -h localhost -p 5432
