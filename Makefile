install:
	poetry lock
	poetry install

lint:
	poetry run black ./src
	poetry run isort ./src
	poetry run flake8 ./src

run:
	cd src/scoring_api && python3 main.py

test:
	cd tests && python3 test.py