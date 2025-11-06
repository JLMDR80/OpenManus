# OpenManus Makefile
# Convenience shortcuts for common development tasks

.PHONY: help setup install test test-cov format lint clean run-cli run-web run-flow check agent tool

# Default target
.DEFAULT_GOAL := help

help: ## Show this help message
	@echo "OpenManus Development Commands"
	@echo "=============================="
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

setup: ## Setup development environment
	@echo "Setting up development environment..."
	@python workflow/setup_env.py

install: ## Install dependencies
	@echo "Installing dependencies..."
	@pip install -r requirements.txt
	@pip install pytest pytest-cov pytest-asyncio black isort autoflake pre-commit

test: ## Run tests
	@echo "Running tests..."
	@python workflow/tasks.py test

test-cov: ## Run tests with coverage
	@echo "Running tests with coverage..."
	@python workflow/tasks.py test --coverage

test-verbose: ## Run tests with verbose output
	@echo "Running tests (verbose)..."
	@python workflow/tasks.py test -v

format: ## Format code with black, isort, and autoflake
	@echo "Formatting code..."
	@python workflow/tasks.py format

lint: ## Run linters
	@echo "Running linters..."
	@python workflow/tasks.py lint

clean: ## Clean build artifacts and cache files
	@echo "Cleaning build artifacts..."
	@python workflow/tasks.py clean

run-cli: ## Run in CLI mode
	@echo "Starting OpenManus CLI..."
	@python main.py

run-web: ## Run in web mode
	@echo "Starting OpenManus web server..."
	@python app.py

run-flow: ## Run in flow mode
	@echo "Starting OpenManus flow mode..."
	@python run_flow.py

check: ## Run health checks
	@echo "Running health checks..."
	@python workflow/tasks.py check

# Development helpers
agent: ## Create a new agent (usage: make agent NAME=MyAgent)
	@if [ -z "$(NAME)" ]; then \
		echo "Error: Please specify NAME (e.g., make agent NAME=MyAgent)"; \
		exit 1; \
	fi
	@python workflow/scaffold.py agent $(NAME)

tool: ## Create a new tool (usage: make tool NAME=my_tool)
	@if [ -z "$(NAME)" ]; then \
		echo "Error: Please specify NAME (e.g., make tool NAME=my_tool)"; \
		exit 1; \
	fi
	@python workflow/scaffold.py tool $(NAME)

# Git helpers
commit: ## Format, lint, and prepare for commit
	@echo "Preparing for commit..."
	@make format
	@make lint
	@echo "Ready to commit!"

# Quick development cycle
dev: ## Quick development cycle: format, lint, test
	@echo "Running development cycle..."
	@make format
	@make lint
	@make test
	@echo "Development cycle complete!"

# All checks before PR
pre-pr: ## Run all checks before creating PR
	@echo "Running pre-PR checks..."
	@make format
	@make lint
	@make test-cov
	@make check
	@echo "All pre-PR checks passed!"
