.PHONY: install test figures paper api frontend docker-up clean all

PYTHON ?= python3
PIP ?= pip3

install:
	$(PIP) install -e ".[all]"
	cd frontend && npm install

test:
	$(PYTHON) -m pytest -q

figures:
	$(PYTHON) -m acceleration_gap.figures -o figures
	mkdir -p paper/figures
	cp -f figures/*.pdf paper/figures/ 2>/dev/null || true
	cp -f figures/*.png paper/figures/ 2>/dev/null || true

paper: figures
	cd paper && latexmk -pdf -interaction=nonstopmode main.tex
	cp -f paper/main.pdf paper/AI_Acceleration_and_Civilizational_Stability.pdf

api:
	uvicorn backend.app:app --host 0.0.0.0 --port 8000 --reload

frontend:
	cd frontend && npm run dev -- --host 0.0.0.0 --port 5173

docker-up:
	docker compose up --build

clean:
	rm -rf figures/*.png figures/*.svg figures/*.pdf
	rm -rf paper/*.aux paper/*.log paper/*.out paper/*.toc paper/*.fls paper/*.fdb_latexmk paper/*.synctex.gz
	rm -rf .pytest_cache src/*.egg-info build dist
	cd frontend && rm -rf dist

all: install test figures paper
