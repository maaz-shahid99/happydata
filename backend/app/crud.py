from sqlalchemy.orm import Session
from . import models

def get_countries(db: Session):
    return db.query(models.Country).order_by(models.Country.name).all()

def get_indicator_series(db: Session, country_iso3: str, indicator_code: str):
    q = db.query(models.IndicatorValue).filter(
        models.IndicatorValue.country_iso3 == country_iso3,
        models.IndicatorValue.indicator_code == indicator_code
    ).order_by(models.IndicatorValue.year)
    return q.all()

def get_happiness_series(db: Session, country_iso3: str):
    return get_indicator_series(db, country_iso3, "WHR.HAPPINESS_SCORE")

def get_region_happiness(db: Session, region: str, year: int):
    q = db.query(models.IndicatorValue).filter(
        models.IndicatorValue.indicator_code == "WHR.HAPPINESS_SCORE",
        models.IndicatorValue.year == year,
    )
    q = q.join(models.Country, models.Country.iso3 == models.IndicatorValue.country_iso3)         .filter(models.Country.region == region)
    return q.all()

def query_region_indicator(db: Session, region: str, indicator_code: str, year:int):
    q = db.query(models.IndicatorValue).filter(
        models.IndicatorValue.indicator_code == indicator_code,
        models.IndicatorValue.year == year
    )
    q = q.join(models.Country, models.Country.iso3 == models.IndicatorValue.country_iso3)         .filter(models.Country.region == region)
    return q.all()
