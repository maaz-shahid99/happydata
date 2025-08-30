from pydantic import BaseModel
from typing import List, Optional

class IndicatorPoint(BaseModel):
    year: int
    value: Optional[float]

class IndicatorSeries(BaseModel):
    country_iso3: str
    indicator_code: str
    indicator_name: str
    series: List[IndicatorPoint]
