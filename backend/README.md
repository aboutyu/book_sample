# Backend — FastAPI

이 폴더는 healthy-day의 API 서버입니다. 웹과 앱이 보낸 이름, 몸무게, 음식 기록을 PostgreSQL에 저장하고 다시 조회합니다. 이름 입력은 로그인이나 인증이 아닙니다. 로컬 테스트 데이터만 사용하세요.

## 파일 구성

| 파일 | 역할 |
| --- | --- |
| `main.py` | DB 접속 설정과 API 경로 |
| `models/` | 이름·몸무게·음식 테이블과 API 입력·출력 모델 |
| `create_tables.py` | 아직 없는 테이블 생성 |
| `test_api.py` | 임시 SQLite DB를 사용하는 API 테스트 |
| `pyproject.toml`, `uv.lock` | Python 패키지와 잠금 정보 |

모델에 관한 설명은 [models/README.md](models/README.md)를 참고하세요.

## 실행

먼저 PostgreSQL을 실행하고 `postgres` 데이터베이스, `book` 계정과 `book-scheme` 스키마를 준비합니다. 준비 방법은 [프로젝트 README](../README.md#2-postgresql-준비)에 있습니다.

PowerShell에서 이 폴더를 기준으로 실행합니다.

```powershell
uv sync
uv run python create_tables.py
uv run uvicorn main:app --reload --port 18080
```

DB 접속 주소는 `main.py`의 `DATABASE_URL`에 있습니다. 주소의 계정과 비밀번호는 로컬 실습용이며, `book` 계정의 기본 스키마는 `book-scheme`이어야 합니다. `create_tables.py`는 없는 테이블을 생성하지만 기존 테이블의 구조를 수정하지는 않습니다.

- 서버 확인: http://127.0.0.1:18080/
- API 문서와 요청 테스트: http://127.0.0.1:18080/docs

## API

| 경로 | 기능 |
| --- | --- |
| `POST /backend/person` | 이름 저장. 이미 있는 이름이면 기존 ID 반환 |
| `GET /backend/weight?person_id=1` | 해당 이름의 몸무게 목록 |
| `POST /backend/weight` | 몸무게 등록 |
| `GET`, `PUT`, `DELETE /backend/weight/{id}` | 몸무게 한 건 조회·수정·삭제 |
| `GET /backend/food?person_id=1` | 해당 이름의 음식 목록 |
| `POST /backend/food` | 음식 등록 |
| `GET`, `PUT`, `DELETE /backend/food/{id}` | 음식 한 건 조회·수정·삭제 |

등록·수정 예시와 전체 흐름은 [프로젝트 README](../README.md#api와-데이터-흐름), 자세한 요청 형식은 서버의 `/docs`를 참고하세요.

## 테스트

```powershell
uv run python -m unittest test_api
```

이 테스트는 PostgreSQL 대신 임시 SQLite DB를 사용해 이름과 기록의 CRUD 및 입력 오류를 확인합니다. 실제 PostgreSQL 연결은 별도로 확인해야 합니다.
