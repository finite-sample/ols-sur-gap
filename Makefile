.PHONY: analysis exhibits paper lint test ci ci-docker

analysis:
	uv run python scripts/grunfeld_cases.py

exhibits: analysis
	uv run python scripts/make_exhibits.py

paper: exhibits
	cd ms && latexmk -xelatex -interaction=nonstopmode ols_sur_gap.tex

lint:
	uv run black --check scripts
	uv run isort --check-only --profile black scripts
	uv run flake8 --max-line-length 88 --extend-ignore E203 scripts

test:
	uv run python -m unittest discover -s scripts -p 'test_*.py' -v

ci: lint analysis test

ci-docker:
	docker run --rm -v "$(CURDIR)":/repo -w /repo python:3.14 \
		sh -ec 'if test -f cases/_work/dynamic_pie/dynamicpie_SI.pdf; then \
			apt-get update -qq && apt-get install -y -qq --no-install-recommends poppler-utils; \
		fi; pip install -q uv; uv sync --frozen; make ci'
