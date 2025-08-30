from .db import engine, SessionLocal, Base
from . import models
from sqlalchemy.orm import Session
import random

def create_schema():
    Base.metadata.create_all(bind=engine)

def seed_demo():
    db: Session = SessionLocal()
    countries = [
        {"iso3":"IND","name":"India","region":"South Asia","lending_group":"Lower middle income"},
        {"iso3":"USA","name":"United States","region":"North America","lending_group":"High income"},
        {"iso3":"NOR","name":"Norway","region":"Europe & Central Asia","lending_group":"High income"}
    ]
    for c in countries:
        if not db.query(models.Country).filter(models.Country.iso3==c["iso3"]).first():
            db.add(models.Country(**c))
    years = list(range(2005, 2024))
    for c in countries:
        for year in years:
            h = round(random.uniform(3.5, 8.0), 2)
            db.add(models.IndicatorValue(country_iso3=c["iso3"],
                                         indicator_code="WHR.HAPPINESS_SCORE",
                                         indicator_name="World Happiness Score",
                                         year=year, value=h))
            gdp = round(random.uniform(500, 70000), 2)
            db.add(models.IndicatorValue(country_iso3=c["iso3"],
                                         indicator_code="NY.GDP.PCAP.CD",
                                         indicator_name="GDP per capita (current US$)",
                                         year=year, value=gdp))
    db.commit()
    db.close()

if __name__ == "__main__":
    create_schema()
    seed_demo()
    print("DB created and demo data seeded.")
