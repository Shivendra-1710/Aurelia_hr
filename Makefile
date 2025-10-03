# Makefile for AureliaHR Backend

.PHONY: help install dev test build run docker-build docker-up docker-down clean

help: ## Show this help message
	@echo "AureliaHR Backend - Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install dependencies
	pip install -r requirements.txt

dev: ## Run development server
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

test: ## Run tests
	pytest tests/ -v --cov=app --cov-report=html

test-watch: ## Run tests in watch mode
	pytest-watch tests/

lint: ## Run linting
	flake8 app/
	black --check app/
	isort --check-only app/

format: ## Format code
	black app/
	isort app/

build: ## Build the application
	python -m build

run: ## Run the application
	python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

docker-build: ## Build Docker image
	docker build -t aureliahr-backend .

docker-up: ## Start Docker containers
	docker-compose up -d

docker-down: ## Stop Docker containers
	docker-compose down

docker-logs: ## View Docker logs
	docker-compose logs -f

docker-shell: ## Open shell in Docker container
	docker-compose exec web bash

db-init: ## Initialize database
	python -c "from config.database import create_tables; create_tables()"

db-seed: ## Seed database with initial data
	python app/models/seed.py

db-reset: ## Reset database
	python -c "from config.database import drop_tables, create_tables; drop_tables(); create_tables()"

celery-worker: ## Start Celery worker
	celery -A app.workflows.tasks worker --loglevel=info

celery-beat: ## Start Celery beat scheduler
	celery -A app.workflows.tasks beat --loglevel=info

celery-flower: ## Start Celery Flower monitoring
	celery -A app.workflows.tasks flower --port=5555

clean: ## Clean up temporary files
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf build/
	rm -rf dist/
	rm -rf .coverage
	rm -rf htmlcov/

setup: install db-init db-seed ## Complete setup for development
	@echo "Setup complete! Run 'make dev' to start the development server."

production: ## Run in production mode
	uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4

health-check: ## Check application health
	curl -f http://localhost:8000/health || exit 1


