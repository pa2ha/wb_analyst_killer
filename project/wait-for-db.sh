#!/bin/bash
set -e

host="$1"
shift
cmd="$@"

# Используем переменные окружения которые уже установлены через env_file
until PGPASSWORD="$SQL_PASSWORD" psql -h "$host" -p "$SQL_PORT" -U "$SQL_USER" -d "$SQL_DATABASE" -c '\q'; do
  >&2 echo "Postgres is unavailable - sleeping"
  sleep 2
done

>&2 echo "Postgres is up - executing command"
exec $cmd