.PHONY: install
install:
	@echo "🚀 Installing environment"
	poetry install --with dev

.PHONY: clone_mindmesh
clone_mindmesh:
	@echo "🚀 Installing environment"
	vaxiom resource download --repo-id 60 --version 0.5.0rc4 --path ./package

.PHONY: lint
lint:
	@echo "🚀 Checking poetry.lock file"
	poetry check --lock
	@echo "🚀 Linting with ruff"
	poetry run ruff check
	@echo "🚀 Linting with multi_agents"
	poetry run pylint multi_agents
	poetry run mypy multi_agents
	@echo "🚀 Checking with app"
	poetry run pylint app
	poetry run mypy app

	@echo "🟢 All checks have passed"

.PHONY: format
format:
	@echo "🚀 Formatting with ruff"
	poetry run ruff format

.PHONY: fix
fix:
	@echo "🚀 Fixing with ruff"
	poetry run ruff check --fix ${path}


.PHONY: run
run:
	if [ -f .env.be ]; then cp .env.be .env; else echo ".env.be not found, skipping copy"; fi
	comet run --app app.main:app --port 8005

.PHONY: run_ui
run_ui:
	if [ -f .env.fe ]; then cp .env.fe .env; else echo ".env.fe not found, skipping copy"; fi
	chainlit run -h ui/app.py --port 8006

.PHONY: clean
clean:
	find . -type f -name "*.py[co]" -delete
	find . -type d -name "__pycache__" -delete
	find . | grep -E '(\.mypy_cache|__pycache__|\.pyc|\.pyo$$)' | xargs rm -rf
