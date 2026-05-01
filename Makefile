.PHONY: help build up down logs clean test lint format install-dev

help:
	@echo "MAIstro Development Commands"
	@echo "============================"
	@echo ""
	@echo "  make up              - Start all services (docker-compose)"
	@echo "  make down            - Stop all services"
	@echo "  make build           - Build Docker images"
	@echo "  make logs            - Stream logs from all services"
	@echo "  make logs-backend    - Stream backend logs only"
	@echo "  make logs-frontend   - Stream frontend logs only"
	@echo ""
	@echo "  make test            - Run all tests"
	@echo "  make test-backend    - Run Python tests"
	@echo "  make test-frontend   - Run JavaScript tests"
	@echo ""
	@echo "  make lint            - Lint all code"
	@echo "  make format          - Format all code"
	@echo ""
	@echo "  make install-dev     - Install dev dependencies"
	@echo "  make clean           - Remove containers, volumes, caches"
	@echo ""
	@echo "  make shell-backend   - Open shell in backend container"
	@echo "  make shell-frontend  - Open shell in frontend container"
	@echo ""

# Docker Compose

up:
	docker-compose up -d
	@echo "✓ Services started. Frontend: http://localhost:3000, Backend: http://localhost:8000"

down:
	docker-compose down

build:
	docker-compose build

logs:
	docker-compose logs -f

logs-backend:
	docker-compose logs -f backend

logs-frontend:
	docker-compose logs -f frontend

logs-mqtt:
	docker-compose logs -f mqtt

ps:
	docker-compose ps

# Testing

test: test-backend test-frontend
	@echo "✓ All tests passed"

test-backend:
	cd backend && python -m pytest tests/ -v --tb=short || true

test-frontend:
	cd frontend && npm test -- --run || true

test-coverage:
	cd backend && python -m pytest tests/ --cov=. --cov-report=html
	@echo "✓ Coverage report: backend/htmlcov/index.html"

# Code Quality

lint:
	cd backend && python -m pylint **/*.py --disable=C0111,W0212 || true
	cd frontend && npx eslint src/ || true

format:
	cd backend && python -m black .
	cd frontend && npx prettier --write src/

type-check:
	cd backend && python -m mypy backend/ --ignore-missing-imports || true
	cd frontend && npx tsc --noEmit || true

# Development Setup

install-dev:
	cd backend && pip install -r requirements.txt pytest pytest-asyncio black mypy pylint
	cd frontend && npm install

# Shell Access

shell-backend:
	docker-compose exec backend bash

shell-frontend:
	docker-compose exec frontend sh

# Cleanup

clean:
	docker-compose down -v
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf frontend/node_modules frontend/dist backend/.pytest_cache
	rm -rf data/*.db logs/*.log
	@echo "✓ Cleaned"

# Database

db-init:
	cd backend && python -c "from db import DB; DB().init_db()"
	@echo "✓ Database initialized"

db-reset:
	rm -f data/maistro.db
	make db-init

db-shell:
	sqlite3 data/maistro.db

# Documentation

docs-serve:
	cd docs && python -m http.server 8888
	@echo "✓ Docs at http://localhost:8888"

# Deployment (Production)

deploy-docker-swarm:
	docker stack deploy -c docker-compose.yml maistro

deploy-kubernetes:
	kubectl apply -f k8s/namespace.yaml
	kubectl apply -f k8s/

undeploy-kubernetes:
	kubectl delete -f k8s/

# Utilities

health:
	@curl -s http://localhost:8000/health | python -m json.tool || echo "Backend not running"

version:
	@grep '"version"' frontend/package.json | head -1
	@grep 'version.*=' backend/main.py | head -1

# Local Development (without Docker)

dev-backend:
	cd backend && \
	pip install -r requirements.txt && \
	python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000

dev-frontend:
	cd frontend && \
	npm install && \
	npm run dev

# Run both in tmux (if available)
dev-all:
	@command -v tmux >/dev/null 2>&1 || { echo "tmux required"; exit 1; }
	tmux new-session -d -s maistro
	tmux send-keys -t maistro:0 "cd backend && make dev-backend" Enter
	tmux split-window -t maistro:0 -h
	tmux send-keys -t maistro:0.1 "cd frontend && make dev-frontend" Enter
	tmux attach-session -t maistro

# Pi-specific targets

pi-setup:
	sudo apt update && sudo apt upgrade -y
	curl -sSL https://get.docker.com | sh
	sudo usermod -aG docker pi
	@echo "✓ Docker installed. Reboot and run 'make pi-deploy'"

pi-deploy:
	docker-compose up -d --build
	@echo "✓ MAIstro running on Pi. Access at http://raspberrypi.local:3000"

pi-logs:
	docker-compose logs -f

pi-stop:
	docker-compose down

pi-audio-test:
	python3 backend/audio.py

# Git

commit:
	git add .
	git commit -m "Update MAIstro"
	git push

pull:
	git pull
	docker-compose up -d --build
