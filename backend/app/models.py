from sqlalchemy import Column, Integer, String, Float
from .db import Base

class Country(Base):
    __tablename__ = "countries"
    id = Column(Integer, primary_key=True, index=True)
    iso3 = Column(String, unique=True, index=True)
    name = Column(String, index=True)
    region = Column(String, index=True)
    lending_group = Column(String, index=True)

class IndicatorValue(Base):
    __tablename__ = "indicator_values"
    id = Column(Integer, primary_key=True, index=True)
    country_iso3 = Column(String, index=True)
    indicator_code = Column(String, index=True)
    indicator_name = Column(String)
    year = Column(Integer, index=True)
    value = Column(Float)
