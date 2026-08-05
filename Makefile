.PHONY: setup validate test pipeline lab clean

setup:
	python -m pip install --upgrade pip
	pip install -r requirements.txt

validate:
	python scripts/validate_setup.py

test:
	pytest -q

pipeline:
	python scripts/run_pipeline.py

lab:
	jupyter lab

clean:
	python scripts/clean_outputs.py
