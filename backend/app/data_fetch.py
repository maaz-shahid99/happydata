import requests
import csv
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from . import models

WORLD_BANK_BASE = "http://api.worldbank.org/v2"

def fetch_worldbank_indicator(country_code: str, indicator_code: str) -> List[Dict[str,Any]]:
    url = f"{WORLD_BANK_BASE}/country/{country_code}/indicator/{indicator_code}"
    params = {"format":"json", "per_page":"2000"}
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()
    if len(data) < 2 or data[1] is None:
        return []
    items = []
    for rec in data[1]:
        year = rec.get("date")
        val = rec.get("value")
        try:
            year_i = int(year)
        except:
            continue
        try:
            valf = float(val) if val is not None else None
        except:
            valf = None
        items.append({"year": year_i, "value": valf})
    return items

def seed_happiness_csv_into_db(db: Session, csv_path: str):
    with open(csv_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            iso3 = row.get("ISO3") or row.get("CountryCode") or row.get("ISO")
            country = row.get("Country") or row.get("CountryName") or ""
            if not iso3:
                continue
            year = int(row["Year"])
            value = float(row["HappinessScore"]) if row.get("HappinessScore") else None
            c = db.query(models.Country).filter(models.Country.iso3==iso3).first()
            if not c:
                c = models.Country(iso3=iso3, name=country, region=None, lending_group=None)
                db.add(c)
            iv = models.IndicatorValue(country_iso3=iso3, indicator_code="WHR.HAPPINESS_SCORE",
                                       indicator_name="World Happiness Score",
                                       year=year, value=value)
            db.add(iv)
        db.commit()
