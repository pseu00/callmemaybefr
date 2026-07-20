UV_CACHE_DIR ?= /sgoinfre/enucci/uv_cache
UV_PROJECT_ENVIRONMENT ?= /sgoinfre/enucci/uv_venv
HF_HOME ?= /sgoinfre/enucci/hf_home

install:
	UV_CACHE_DIR=$(UV_CACHE_DIR) UV_PROJECT_ENVIRONMENT=$(UV_PROJECT_ENVIRONMENT) uv sync

run:
	UV_CACHE_DIR=$(UV_CACHE_DIR) UV_PROJECT_ENVIRONMENT=$(UV_PROJECT_ENVIRONMENT) HF_HOME=$(HF_HOME) uv run python -m src

debug:
	UV_CACHE_DIR=$(UV_CACHE_DIR) UV_PROJECT_ENVIRONMENT=$(UV_PROJECT_ENVIRONMENT) HF_HOME=$(HF_HOME) uv run python -m pdb -m src

clean:
	rm -rf __pycache__ src/__pycache__ .mypy_cache
	find . -type d -name "__pycache__" -exec rm -rf {} +

lint:
	flake8 src/
	UV_CACHE_DIR=$(UV_CACHE_DIR) UV_PROJECT_ENVIRONMENT=$(UV_PROJECT_ENVIRONMENT) HF_HOME=$(HF_HOME) uv run mypy src/ --config-file mypy.ini

lint-strict:
	flake8 src/
	UV_CACHE_DIR=$(UV_CACHE_DIR) UV_PROJECT_ENVIRONMENT=$(UV_PROJECT_ENVIRONMENT) HF_HOME=$(HF_HOME) uv run mypy src/ --strict --config-file mypy.ini
