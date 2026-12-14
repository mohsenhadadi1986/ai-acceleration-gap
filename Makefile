# Regenerates figures and builds the educational PDF.
.PHONY: figures pdf paper test install backend frontend docker-up docker-down

install:
	pip install -e ".[dev,api]"
	pip install -r backend/requirements.txt

PYTHON ?= python3

figures:
	$(PYTHON) scripts/generate_figures.py

pdf: figures
	cd paper && pdflatex -interaction=nonstopmode main.tex && pdflatex -interaction=nonstopmode main.tex
	cp paper/main.pdf paper/When_AI_Generates_Faster_Than_We_Can_Verify.pdf
	mkdir -p frontend/public/paper
	cp paper/main.pdf frontend/public/paper/When_AI_Generates_Faster_Than_We_Can_Verify.pdf
	@echo "PDF: paper/When_AI_Generates_Faster_Than_We_Can_Verify.pdf"
	@echo "Also: frontend/public/paper/When_AI_Generates_Faster_Than_We_Can_Verify.pdf"

paper: pdf

test:
	pytest -q tests backend/tests

backend:
	cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

frontend:
	cd frontend && npm run dev -- --host 0.0.0.0 --port 5173

docker-up:
	docker compose up --build

docker-down:
	docker compose down
