# AsYouWant — commandes usuelles
# Usage : make <cible>
.PHONY: install migrate seed run test coverage clean

install:
	pip install -r requirements.txt

migrate:
	alembic upgrade head

seed:
	python seed.py

seed-reset:
	python seed.py --reset

run:
	uvicorn app.main:app --reload

test:
	pytest -v

coverage:
	pytest --cov=app --cov-report=term-missing

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	rm -f .coverage
