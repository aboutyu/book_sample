# 바이브코딩 전 해봐야 할 풀스택 개발

> AI에게 코드를 맡기기 전에 직접 경험하는 DB·API·웹·앱의 전체 흐름

이 저장소는 **《바이브코딩 전 해봐야 할 풀스택 개발》**(가제)의 예제 프로젝트 **healthy-day**입니다. 몸무게와 음식 기록 서비스를 직접 만들며 각 기술의 역할과 데이터의 흐름을 익힙니다. 이후 그 경험을 바탕으로 AI가 작성한 코드와 변경 사항을 이해하고 검증합니다.

[책의 기준 문서](https://app.notion.com/p/yutaehun/2eabdc9cccd9808990d2d72fd89e712e?source=copy_link)

## 만들 서비스

```text
React 웹 ───┐
            ├── HTTP / REST API → FastAPI → PostgreSQL
Flutter 앱 ─┘
```

PART 4까지 만들 기본 샘플의 사용 흐름은 다음과 같습니다.

1. 이름을 입력하고 데이터베이스에 저장합니다.
2. 몸무게와 음식 기록을 입력합니다.
3. 기록의 날짜와 입력 내용을 확인합니다.
4. 그래프 라이브러리를 사용해 기록을 시각화합니다.

몸무게와 음식 기록은 등록·조회·수정·삭제(CRUD)할 수 있습니다. 웹과 앱은 같은 API와 데이터를 사용합니다. 이름 입력은 회원가입이나 로그인이 아닙니다. 기본 샘플은 로컬 학습용이므로 테스트 데이터만 사용하고 인터넷에 공개하지 않습니다. 같은 이름을 입력하면 같은 기록을 불러오고, 날짜는 직접 입력하며 몸무게 변화를 그래프로 표시합니다.

책의 PART 1~5에서는 서비스를 직접 만들고 연결합니다. PART 5에서는 Docker를 이용한 로컬 배포를 별도로 실습합니다. PART 6에서는 AI 코딩 도구로 회원가입·로그인·로그아웃·회원탈퇴와 사용자별 기록 접근 제한을 추가하고 변경 사항을 검증할 예정입니다. 기존 이름과 기록을 계정에 연결하는 방법과 회원탈퇴 시 기록 처리 방식은 구현 전에 정합니다. AI 모델이나 채팅 기능을 서비스에 구현하는 프로젝트는 아닙니다.

## 현재 구현 상태

- 이름 저장과 이름별 몸무게·음식 기록의 등록·조회·수정·삭제 API를 구현했습니다. 같은 이름을 다시 입력하면 같은 기록을 불러옵니다. 이는 인증이나 접근 제한이 아닙니다.
- 웹과 Flutter 네이티브 앱에 날짜별 기록 화면과 몸무게 변화 그래프를 구현했습니다. 기록 날짜는 직접 입력합니다. 그래프는 날짜순 몸무게를 표시하며, 음식은 목록으로 확인합니다.
- 백엔드 API는 임시 SQLite와 Docker의 PostgreSQL 17.12에서 검증했습니다. macOS의 브라우저에서 이름·몸무게·음식 저장과 그래프 표시를 확인했습니다. Windows 11과 모바일 기기에서의 전체 연결은 아직 검증하지 않았습니다.
- Docker 배포와 회원가입·로그인·로그아웃·회원탈퇴는 별도 실습으로 준비할 예정입니다.

## 기술 구성

| 영역 | 기술 및 역할 |
| --- | --- |
| 기준 환경 | Windows 11, PowerShell |
| 데이터베이스 | PostgreSQL 17, Windows 직접 설치 또는 로컬 개발용 Docker |
| API | Python 3.13, uv, FastAPI |
| 웹 | Node.js 24.14.0 기준, React, Vite, TypeScript, 그래프: Recharts 3.11.3 |
| 앱 | Flutter, Dart, 그래프: fl_chart 1.3.2 |
| 배포 실습 | Docker Desktop / Compose, PART 5에서 별도 도입 예정 |

현재 웹은 TypeScript로 생성되어 있으며 책의 기준 문서는 JavaScript/React를 제시합니다. 최종 예제와 설명은 개발 과정에서 일치시킬 예정입니다. 패키지 요구사항과 잠금 파일은 각 프로젝트에서 확인할 수 있으며, 최종 검증 버전은 확정 후 기록합니다.

## 폴더 구조

```text
book_sample/
├── backend/       # Python / FastAPI
│   └── models/    # 이름·몸무게·음식 모델
├── frontend/      # React / Vite
├── mobile/        # Flutter
├── prompt/        # 작업지시서와 프롬프트를 둘 폴더
├── AGENTS.md      # 에이전트 공통 작업 지침
└── README.md
```

## 현재 코드 실행하기

### 1. 준비

Windows 11에 Git, Python 3.13, uv, Node.js, Flutter SDK를 설치합니다. DB는 PostgreSQL을 직접 설치하거나 아래의 로컬 개발용 Docker 컨테이너를 사용할 수 있습니다. Flutter는 `flutter doctor`로 개발환경을 점검합니다. 책의 PART 1~4는 직접 설치를 기준으로 하며, 아래 Docker 구성은 현재 개발과 검증을 위한 선택 사항입니다.

```powershell
git --version
python --version
uv --version
node --version
npm --version
flutter doctor
```

```powershell
git clone https://github.com/aboutyu/book_sample.git
cd book_sample
```

### 2. PostgreSQL 준비

현재 개발 환경에서는 PostgreSQL 17을 Docker 컨테이너 `healthy-day-postgres`로 실행합니다. 데이터베이스는 `postgres`, 스키마는 `book-scheme`, 실습 계정과 비밀번호는 `book` / `test`입니다. 하이픈이 있는 스키마 이름은 SQL에서 `"book-scheme"`처럼 큰따옴표로 감쌉니다.

새 환경에서 처음 한 번만 Docker Desktop을 실행한 뒤 PowerShell에서 다음을 실행합니다. 이미 같은 컨테이너가 있다면 다시 생성하지 말고 `docker start healthy-day-postgres`로 시작합니다.

```powershell
docker pull postgres:17
docker run -d --name healthy-day-postgres --restart unless-stopped -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=qweasd123 -p 127.0.0.1:5432:5432 -v healthy-day-postgres-data:/var/lib/postgresql/data postgres:17
docker exec -it healthy-day-postgres psql -U postgres -d postgres
```

PostgreSQL이 아직 시작 중이라면 잠시 후 `psql` 명령을 다시 실행합니다. 접속한 SQL 화면에서 아래를 실행하고 `\q`로 나갑니다.

```sql
CREATE ROLE book LOGIN PASSWORD 'test';
CREATE SCHEMA "book-scheme" AUTHORIZATION book;
ALTER ROLE book IN DATABASE postgres SET search_path TO "book-scheme";
GRANT CONNECT ON DATABASE postgres TO book;
```

이 SQL은 새 컨테이너를 준비할 때 한 번만 실행합니다. 관리자 계정은 `postgres` / `qweasd123`입니다. 위 비밀번호는 로컬 테스트 전용입니다. DB 포트는 이 컴퓨터의 `127.0.0.1`에만 열리며, 데이터는 Docker 볼륨 `healthy-day-postgres-data`에 보관됩니다. 컨테이너를 중지하려면 `docker stop healthy-day-postgres`를 사용합니다.

책의 기준 환경처럼 Windows에 PostgreSQL을 직접 설치하는 경우에도 같은 데이터베이스, 계정, 스키마 및 `search_path`를 준비하면 아래 API 설정을 사용할 수 있습니다. 직접 설치한 DB와 Docker DB를 동시에 사용한다면 포트가 충돌하지 않도록 구분하세요.

### 3. API 실행

새 PowerShell에서 저장소의 `backend` 폴더로 이동합니다.

```powershell
cd backend
uv sync
uv run python create_tables.py
uv run uvicorn main:app --reload --port 18080
```

DB 접속 주소는 로컬 실습용으로 `backend/main.py`의 `DATABASE_URL`에 직접 적혀 있습니다. 접속 정보가 다르면 이 값을 수정하세요. 이 설정은 실제 서비스에 사용하지 않습니다. `book` 계정의 기본 스키마가 `book-scheme`으로 설정되어야 합니다. `create_tables.py`는 없는 테이블만 생성하며, 기존 테이블 구조를 변경하지는 않습니다.

- [API 응답](http://127.0.0.1:18080/): 서버 확인
- [API 문서](http://127.0.0.1:18080/docs): Swagger에서 요청 확인

DB 확인이 실패하면 PostgreSQL 서비스, 포트 `5432`, 계정과 스키마를 확인하세요.

### 4. 웹 실행

다른 터미널에서 실행합니다.

```powershell
cd frontend
npm install
npm run dev
```

웹의 API 주소는 `frontend/src/App.tsx`에 `http://127.0.0.1:18080/backend`로 직접 적혀 있습니다. API 포트를 바꾸면 이 주소도 함께 수정하세요.

터미널에 표시된 주소(기본 `http://localhost:5173`)에서 이름을 입력한 뒤 몸무게와 음식 기록을 관리합니다. 화면 내 링크로 이동해야 입력한 이름이 유지됩니다. 새로고침하면 이름을 다시 입력합니다. `npm run build`로 빌드하고 `npm run lint`로 코드 검사를 실행할 수 있습니다.

### 5. 앱 실행

다른 터미널에서 실행합니다. 실행할 기기나 에뮬레이터가 준비되어 있어야 합니다.

```powershell
cd mobile
flutter pub get
flutter devices
flutter run
```

이 앱은 Dart의 `dart:io`를 사용하므로 Flutter 웹이 아닌 네이티브 기기에서 실행합니다. 특정 기기에서 실행하려면 `flutter run -d <기기 ID>`를 사용합니다. 실행 중 `r`은 hot reload, `R`은 hot restart, `q`는 종료입니다.

앱의 API 주소 기본값은 Android 에뮬레이터에서 `http://10.0.2.2:18080`, 그 외 네이티브 환경에서는 `http://127.0.0.1:18080`입니다. Android 에뮬레이터나 별도 기기에서 접근하려면 API 서버를 `uv run uvicorn main:app --reload --host 0.0.0.0 --port 18080`으로 실행하고, 실기기는 같은 로컬 네트워크의 PC 주소를 앱에 입력합니다. 이 설정은 로컬 테스트 환경에서만 사용하세요. 기기별 네트워크와 방화벽 설정에 따라 추가 설정이 필요할 수 있습니다.

`backend/models/`에는 데이터베이스 테이블과 API 입력·출력 모델을 이름(`person.py`), 몸무게(`weight.py`), 음식(`food.py`)별로 나누어 둡니다. `base.py`는 테이블 모델이 함께 사용하는 기본 클래스입니다.

## API와 데이터 흐름

`POST /backend/person`에 `{"name": "하루"}`를 보내면 저장된 이름과 `id`를 반환합니다. 같은 이름은 기존 ID를 반환합니다. 이후 기록의 `person_id`로 이 이름을 연결합니다. 이름만 알면 기록에 접근할 수 있으므로 테스트 데이터만 사용하세요.

- 몸무게: `/backend/weight`, 음식: `/backend/food`
- 목록 `GET`에는 `?person_id=1`을 붙이고, 등록은 `POST`를 사용합니다.
- 단건 `GET`, 전체 수정 `PUT`, 삭제 `DELETE`는 각각 `/{id}`를 붙입니다.
- 몸무게 입력 예: `{"person_id": 1, "recorded_on": "2026-12-12", "kg": 70.5}`
- 음식 입력 예: `{"person_id": 1, "recorded_on": "2026-12-12", "description": "밥"}`
- 잘못된 입력은 422, 존재하지 않는 이름이나 기록은 404를 반환합니다. 상세 명세는 실행 중인 API의 `/docs`에서 확인합니다.

그래프에는 간단한 선 그래프를 제공하는 Recharts와 fl_chart를 사용했습니다. 그래프 외의 UI와 HTTP 호출은 플랫폼 기본 기능으로 구성했습니다. PART 5의 Docker 배포 실습 DB는 현재 개발 DB와 분리하며, PART 6의 인증 확장 샘플은 기본 샘플과 변경 이력을 구분할 예정입니다.

## 폴더별 안내

[백엔드](backend/README.md), [모델](backend/models/README.md), [웹](frontend/README.md), [앱](mobile/README.md), [프롬프트](prompt/README.md)의 역할과 사용 방법은 각 폴더의 README를 참고하세요.

## 작업지시서와 프롬프트

[작업지시서](prompt/작업지시서.md)에 프로젝트 범위, 경로와 코드 작성 원칙을 정리했습니다. [바이브코딩 프롬프트](prompt/바이브코딩-프롬프트.md)는 계획, 단계별 구현과 검증에 사용할 수 있습니다. UI는 기본 요소를 사용하고 API는 내장 기능으로 호출하며, 그래프에는 라이브러리를 사용합니다.

## 라이선스

예제 코드의 라이선스 정책은 출간 및 저장소 공개 범위에 맞추어 추후 공개합니다.
