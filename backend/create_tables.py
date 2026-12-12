from main import Base, engine

Base.metadata.create_all(engine)
print("테이블 준비 완료")
