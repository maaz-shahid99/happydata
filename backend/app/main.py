from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from .db import SessionLocal
from . import models, crud, data_fetch
from .seed_data import create_schema, seed_demo
import uvicorn

create_schema()

app = FastAPI(title="HappyData API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.on_event("startup")
def startup_event():
    db = SessionLocal()
    cnt = db.query(models.Country).count()
    if cnt == 0:
        seed_demo()
    db.close()

@app.get("/api/countries")
def api_countries(db: Session = Depends(get_db)):
    rows = crud.get_countries(db)
    return [{"iso3": r.iso3, "name": r.name, "region": r.region, "lending_group": r.lending_group} for r in rows]

@app.get("/api/indicator/{iso3}/{indicator_code}")
def api_indicator_series(iso3: str, indicator_code: str, db: Session = Depends(get_db)):
    rows = crud.get_indicator_series(db, iso3.upper(), indicator_code)
    if not rows:
        raise HTTPException(status_code=404, detail="No data found")
    series = [{"year": r.year, "value": r.value} for r in rows]
    return {"country_iso3": iso3.upper(), "indicator_code": indicator_code, "series": series}

@app.get("/api/happiness/{iso3}")
def api_happiness(iso3: str, db: Session = Depends(get_db)):
    rows = crud.get_happiness_series(db, iso3.upper())
    if not rows:
        raise HTTPException(status_code=404, detail="No happiness data")
    return {"country_iso3": iso3.upper(), "indicator_code":"WHR.HAPPINESS_SCORE",
            "series":[{"year":r.year,"value":r.value} for r in rows]}

@app.get("/api/region/happiness/{region}/{year}")
def api_region_happiness(region: str, year: int, db: Session = Depends(get_db)):
    rows = crud.get_region_happiness(db, region, year)
    return [{"country_iso3": r.country_iso3, "year": r.year, "value": r.value} for r in rows]

@app.get("/api/region/indicator/{region}/{indicator}/{year}")
def api_region_indicator(region: str, indicator: str, year: int, db: Session = Depends(get_db)):
    rows = crud.query_region_indicator(db, region, indicator, year)
    return [{"country_iso3": r.country_iso3, "year": r.year, "value": r.value} for r in rows]

@app.post("/api/fetch_worldbank/{country}/{indicator_code}")
def fetch_worldbank_to_db(country: str, indicator_code: str, db: Session = Depends(get_db)):
    items = data_fetch.fetch_worldbank_indicator(country, indicator_code)
    for it in items:
        if it["value"] is None:
            continue
        db.add(models.IndicatorValue(country_iso3=country.upper(),
                                     indicator_code=indicator_code,
                                     indicator_name=indicator_code,
                                     year=it["year"],
                                     value=it["value"]))
    db.commit()
    return {"inserted": len(items)}

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
