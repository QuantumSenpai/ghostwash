.PHONY: dev api model detectors media-model text-model warmup test

dev:
	sh scripts/dev.sh

api:
	PYTHONPATH=. uvicorn api.app.main:app --port 8000

model:
	PYTHONPATH=. python scripts/download_model.py

detectors:
	PYTHONPATH=. python scripts/download_detectors.py

media-model:
	PYTHONPATH=. python scripts/download_detectors.py media

text-model:
	PYTHONPATH=. python scripts/download_detectors.py text

warmup:
	PYTHONPATH=. python scripts/warmup.py

test:
	python -m pytest -q
