from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from models.base import Base
from models.food import Food, FoodInput, FoodOutput
from models.person import Person, PersonInput, PersonOutput
from models.weight import Weight, WeightInput, WeightOutput

# 로컬 실습용 PostgreSQL 접속 정보
DATABASE_URL = "postgresql+psycopg://book:test@127.0.0.1:5432/postgres"

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)


# 데이터베이스 세션 열기와 닫기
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
# API 서버 응답 확인
def root():
    return {"message": "healthy-day API"}


@app.post("/backend/person", response_model=PersonOutput)
# 이름 저장 또는 기존 이름 조회
def save_person(data: PersonInput, db: DbSession):
    person = db.scalar(select(Person).where(Person.name == data.name))
    if person is None:
        person = Person(name=data.name)
        db.add(person)
        db.commit()
        db.refresh(person)
    return person


# 이름 존재 여부 확인
def check_person(db: Session, person_id: int):
    if db.get(Person, person_id) is None:
        raise HTTPException(status_code=404, detail="이름을 찾을 수 없습니다.")


# ID로 기록 조회
def find_record(db: Session, model, record_id: int):
    record = db.get(model, record_id)
    if record is None:
        raise HTTPException(status_code=404, detail="기록을 찾을 수 없습니다.")
    return record


@app.get("/backend/weight", response_model=list[WeightOutput])
# 몸무게 기록 목록 조회
def list_weights(person_id: int, db: DbSession):
    check_person(db, person_id)
    return db.scalars(select(Weight).where(Weight.person_id == person_id).order_by(Weight.recorded_on, Weight.id)).all()


@app.post("/backend/weight", response_model=WeightOutput, status_code=201)
# 몸무게 기록 등록
def create_weight(data: WeightInput, db: DbSession):
    check_person(db, data.person_id)
    record = Weight(**data.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@app.get("/backend/weight/{record_id}", response_model=WeightOutput)
# 몸무게 기록 한 건 조회
def get_weight(record_id: int, db: DbSession):
    return find_record(db, Weight, record_id)


@app.put("/backend/weight/{record_id}", response_model=WeightOutput)
# 몸무게 기록 수정
def update_weight(record_id: int, data: WeightInput, db: DbSession):
    check_person(db, data.person_id)
    record = find_record(db, Weight, record_id)
    record.person_id, record.recorded_on, record.kg = data.person_id, data.recorded_on, data.kg
    db.commit()
    db.refresh(record)
    return record


@app.delete("/backend/weight/{record_id}", status_code=204)
# 몸무게 기록 삭제
def delete_weight(record_id: int, db: DbSession):
    db.delete(find_record(db, Weight, record_id))
    db.commit()


@app.get("/backend/food", response_model=list[FoodOutput])
# 음식 기록 목록 조회
def list_foods(person_id: int, db: DbSession):
    check_person(db, person_id)
    return db.scalars(select(Food).where(Food.person_id == person_id).order_by(Food.recorded_on, Food.id)).all()


@app.post("/backend/food", response_model=FoodOutput, status_code=201)
# 음식 기록 등록
def create_food(data: FoodInput, db: DbSession):
    check_person(db, data.person_id)
    record = Food(**data.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@app.get("/backend/food/{record_id}", response_model=FoodOutput)
# 음식 기록 한 건 조회
def get_food(record_id: int, db: DbSession):
    return find_record(db, Food, record_id)


@app.put("/backend/food/{record_id}", response_model=FoodOutput)
# 음식 기록 수정
def update_food(record_id: int, data: FoodInput, db: DbSession):
    check_person(db, data.person_id)
    record = find_record(db, Food, record_id)
    record.person_id, record.recorded_on, record.description = data.person_id, data.recorded_on, data.description
    db.commit()
    db.refresh(record)
    return record


@app.delete("/backend/food/{record_id}", status_code=204)
# 음식 기록 삭제
def delete_food(record_id: int, db: DbSession):
    db.delete(find_record(db, Food, record_id))
    db.commit()
