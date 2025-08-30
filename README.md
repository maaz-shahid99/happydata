# HappyData (FastAPI + HTML/CSS/JS)

## Run backend (dev)
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
python -m app.seed_data
uvicorn app.main:app --reload
```

## Run frontend
Open `frontend/index.html` in your browser, or run:
```bash
cd frontend
python -m http.server 5500
# browse http://localhost:5500
```

## Notes
- Demo data is seeded on first run, so charts work immediately.
- Use `POST /api/fetch_worldbank/{country}/{indicator}` to ingest World Bank series.
