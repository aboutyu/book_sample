import os
from datetime import date
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import Date, Float, ForeignKey, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

DATABASE_URL = os.environ.get("DATABASE_URL", "")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL 환경변수를 설정하세요.")

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


class Person(Base):
    __tablename__ = "people"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)


class Weight(Base):
    __tablename__ = "weights"
    id: Mapped[int] = mapped_column(primary_key=True)
    person_id: Mapped[int] = mapped_column(ForeignKey("people.id"))
    recorded_on: Mapped[date] = mapped_column(Date)
    kg: Mapped[float] = mapped_column(Float)


class Food(Base):
    __tablename__ = "foods"
    id: Mapped[int] = mapped_column(primary_key=True)
    person_id: Mapped[int] = mapped_column(ForeignKey("people.id"))
    recorded_on: Mapped[date] = mapped_column(Date)
    description: Mapped[str] = mapped_column(String(200))


class PersonInput(BaseModel):
    name: str = Field(min_length=1, max_length=50)

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("이름을 입력하세요.")
        return value


class PersonOutput(PersonInput):
    model_config = ConfigDict(from_attributes=True)
    id: int


class WeightInput(BaseModel):
    person_id: int = Field(gt=0)
    recorded_on: date
    kg: float = Field(gt=0, le=500, allow_inf_nan=False)


class WeightOutput(WeightInput):
    model_config = ConfigDict(from_attributes=True)
    id: int


class FoodInput(BaseModel):
    person_id: int = Field(gt=0)
    recorded_on: date
    description: str = Field(min_length=1, max_length=200)

    @field_validator("description")
    @classmethod
    def clean_description(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("음식을 입력하세요.")
        return value


class FoodOutput(FoodInput):
    model_config = ConfigDict(from_attributes=True)
    id: int


def get_db():
    with SessionLocal() as db:
        yield db


DbSession = Annotated[Session, Depends(get_db)]
app = FastAPI(title="healthy-day")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type"],
)


@app.get("/")
def root():
    return {"message": "healthy-day API"}


@app.post("/backend/person", response_model=PersonOutput)
def save_person(data: PersonInput, db: DbSession):
    person = db.scalar(select(Person).where(Person.name == data.name))
    if person is None:
        person = Person(name=data.name)
        db.add(person)
        db.commit()
        db.refresh(person)
    return person


def check_person(db: Session, person_id: int):
    if db.get(Person, person_id) is None:
        raise HTTPException(status_code=404, detail="이름을 찾을 수 없습니다.")


def find_record(db: Session, model, record_id: int):
    record = db.get(model, record_id)
    if record is None:
        raise HTTPException(status_code=404, detail="기록을 찾을 수 없습니다.")
    return record


@app.get("/backend/weight", response_model=list[WeightOutput])
def list_weights(person_id: int, db: DbSession):
    check_person(db, person_id)
    return db.scalars(select(Weight).where(Weight.person_id == person_id).order_by(Weight.recorded_on, Weight.id)).all()


@app.post("/backend/weight", response_model=WeightOutput, status_code=201)
def create_weight(data: WeightInput, db: DbSession):
    check_person(db, data.person_id)
    record = Weight(**data.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@app.get("/backend/weight/{record_id}", response_model=WeightOutput)
def get_weight(record_id: int, db: DbSession):
    return find_record(db, Weight, record_id)


@app.put("/backend/weight/{record_id}", response_model=WeightOutput)
def update_weight(record_id: int, data: WeightInput, db: DbSession):
    check_person(db, data.person_id)
    record = find_record(db, Weight, record_id)
    record.person_id, record.recorded_on, record.kg = data.person_id, data.recorded_on, data.kg
    db.commit()
    db.refresh(record)
    return record


@app.delete("/backend/weight/{record_id}", status_code=204)
def delete_weight(record_id: int, db: DbSession):
    db.delete(find_record(db, Weight, record_id))
    db.commit()


@app.get("/backend/food", response_model=list[FoodOutput])
def list_foods(person_id: int, db: DbSession):
    check_person(db, person_id)
    return db.scalars(select(Food).where(Food.person_id == person_id).order_by(Food.recorded_on, Food.id)).all()


@app.post("/backend/food", response_model=FoodOutput, status_code=201)
def create_food(data: FoodInput, db: DbSession):
    check_person(db, data.person_id)
    record = Food(**data.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@app.get("/backend/food/{record_id}", response_model=FoodOutput)
def get_food(record_id: int, db: DbSession):
    return find_record(db, Food, record_id)


@app.put("/backend/food/{record_id}", response_model=FoodOutput)
def update_food(record_id: int, data: FoodInput, db: DbSession):
    check_person(db, data.person_id)
    record = find_record(db, Food, record_id)
    record.person_id, record.recorded_on, record.description = data.person_id, data.recorded_on, data.description
    db.commit()
    db.refresh(record)
    return record


@app.delete("/backend/food/{record_id}", status_code=204)
def delete_food(record_id: int, db: DbSession):
    db.delete(find_record(db, Food, record_id))
    db.commit()
