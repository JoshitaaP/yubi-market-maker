.PHONY: run test

run:
	python -m src.main --seed 2026 --steps 20000

test:
	python -m unittest discover -s tests -v
