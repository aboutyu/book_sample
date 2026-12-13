from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Base


class Person(Base):
    __tablename__ = "people"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)


class PersonInput(BaseModel):
    name: str = Field(min_length=1, max_length=50)

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        # 이름 앞뒤 공백 제거 및 빈 이름 확인
        value = value.strip()
        if not value:
            raise ValueError("이름을 입력하세요.")
        return value


class PersonOutput(PersonInput):
    model_config = ConfigDict(from_attributes=True)
    id: int
