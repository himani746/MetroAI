#!/bin/bash
# deploy.sh — Run this on the EC2 server to deploy or update the app
# Usage: bash deploy.sh

set -e

echo "==> Pulling latest code..."
git pull origin main

echo "==> Building and starting containers..."
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build

echo "==> Waiting for API to be healthy..."
until curl -sf http://localhost:8000/api/v1/health > /dev/null; do
  echo "   waiting..."
  sleep 3
done

echo "==> Running database migrations..."
docker compose exec -T api alembic upgrade head

echo "==> Seeding admin user (skipped if already exists)..."
docker compose exec -T api python seed_admin.py

echo "==> Seeding stations and trains..."
TOKEN=$(curl -sf -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"${ADMIN_EMAIL:-admin@kochimetro.com}\",\"password\":\"${ADMIN_PASSWORD:-Admin@Metro2025!}\"}" \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

curl -sf -X POST http://localhost:8000/api/v1/stations/seed \
  -H "Authorization: Bearer $TOKEN" > /dev/null && echo "   stations seeded"

curl -sf -X POST http://localhost:8000/api/v1/trains/seed \
  -H "Authorization: Bearer $TOKEN" > /dev/null && echo "   trains seeded"

echo ""
echo "==> Deploy complete!"
echo "    API health: $(curl -sf http://localhost:8000/api/v1/health)"
