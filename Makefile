.PHONY: analysis lint test ci ci-docker

analysis:
	uv run python scripts/grunfeld_cases.py

lint:
	uv run black --check scripts
	uv run isort --check-only --profile black scripts
	uv run flake8 --max-line-length 88 --extend-ignore E203 scripts

ci: lint analysis

ci-docker:
	docker run --rm -v "$(CURDIR)":/repo -w /repo python:3.12 \
		sh -c "pip install -q uv && uv sync --frozen && make ci"
