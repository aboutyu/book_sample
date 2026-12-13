from datetime import date

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import Date, Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Base


class Weight(Base):
    __tablename__ = "weights"
    id: Mapped[int] = mapped_column(primary_key=True)
    person_id: Mapped[int] = mapped_column(ForeignKey("people.id"))
    recorded_on: Mapped[date] = mapped_column(Date)
    kg: Mapped[float] = mapped_column(Float)


class WeightInput(BaseModel):
    person_id: int = Field(gt=0)
    recorded_on: date
    kg: float = Field(gt=0, le=500, allow_inf_nan=False)


class WeightOutput(WeightInput):
    model_config = ConfigDict(from_attributes=True)
    id: int
