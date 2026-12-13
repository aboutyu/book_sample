from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import Date, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Base


class Food(Base):
    __tablename__ = "foods"
    id: Mapped[int] = mapped_column(primary_key=True)
    person_id: Mapped[int] = mapped_column(ForeignKey("people.id"))
    recorded_on: Mapped[date] = mapped_column(Date)
    description: Mapped[str] = mapped_column(String(200))


class FoodInput(BaseModel):
    person_id: int = Field(gt=0)
    recorded_on: date
    description: str = Field(min_length=1, max_length=200)

    @field_validator("description")
    @classmethod
    def clean_description(cls, value: str) -> str:
        # 음식 이름 앞뒤 공백 제거 및 빈 내용 확인
        value = value.strip()
        if not value:
            raise ValueError("음식을 입력하세요.")
        return value


class FoodOutput(FoodInput):
    model_config = ConfigDict(from_attributes=True)
    id: int
