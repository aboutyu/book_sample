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

몸무게와 음식 기록은 등록·조회·수정·삭제(CRUD)할 수 있도록 구현할 예정입니다. 웹과 앱은 같은 API와 데이터를 사용합니다. 이름 입력은 회원가입이나 로그인이 아닙니다. 기본 샘플은 로컬 학습용이므로 테스트 데이터만 사용하고 인터넷에 공개하지 않습니다. 이름과 기록의 연결, 날짜 입력 방식, 그래프에 표시할 데이터와 라이브러리는 설계할 때 정합니다.

책의 PART 1~5에서는 서비스를 직접 만들고 연결합니다. PART 5에서는 Docker를 이용한 로컬 배포를 별도로 실습합니다. PART 6에서는 AI 코딩 도구로 회원가입·로그인·로그아웃·회원탈퇴와 사용자별 기록 접근 제한을 추가하고 변경 사항을 검증할 예정입니다. 기존 이름과 기록을 계정에 연결하는 방법과 회원탈퇴 시 기록 처리 방식은 구현 전에 정합니다. AI 모델이나 채팅 기능을 서비스에 구현하는 프로젝트는 아닙니다.

## 현재 구현 상태

프로젝트는 초기 개발 단계입니다.

- Backend: `GET /`와 PostgreSQL 접속을 확인하는 `GET /db-check`가 작성되어 있습니다.
- Frontend: React/Vite 초기 화면입니다.
- Mobile: Flutter 초기 프로젝트입니다.
- 이름 저장, 날짜별 몸무게·음식 CRUD, 그래프, 웹·앱의 API 연결, 환경변수 설정은 아직 구현되지 않았습니다. Docker 배포와 인증 기능도 각각 별도 실습으로 준비할 예정입니다.

아래 실행 방법은 **현재 작성된 초기 프로젝트**를 확인하기 위한 것입니다. 전체 서비스의 실행 및 Windows 11 신규 환경 재현 검증은 완료 후 갱신합니다.

## 기술 구성

| 영역 | 기술 및 역할 |
| --- | --- |
| 기준 환경 | Windows 11, PowerShell |
| 데이터베이스 | PostgreSQL 직접 설치 및 Windows 서비스로 실행 |
| API | Python 3.13, uv, FastAPI |
| 웹 | Node.js 24.14.0 기준, React, Vite, TypeScript |
| 앱 | Flutter, Dart |
| 배포 실습 | Docker Desktop / Compose, PART 5에서 별도 도입 예정 |

현재 웹은 TypeScript로 생성되어 있으며 책의 기준 문서는 JavaScript/React를 제시합니다. 최종 예제와 설명은 개발 과정에서 일치시킬 예정입니다. 패키지 요구사항과 잠금 파일은 각 프로젝트에서 확인할 수 있으며, 최종 검증 버전은 확정 후 기록합니다.

## 폴더 구조

```text
book_sample/
├── backend/       # Python / FastAPI
├── frontend/      # React / Vite
├── mobile/        # Flutter
├── prompt/        # 작업지시서와 프롬프트를 둘 폴더
├── AGENTS.md      # 에이전트 공통 작업 지침
└── README.md
```

## 현재 코드 실행하기

### 1. 준비

Windows 11에 Git, Python 3.13, uv, Node.js, PostgreSQL, Flutter SDK를 각각 설치합니다. PostgreSQL 서비스가 실행 중인지 확인하고, Flutter는 `flutter doctor`로 개발환경을 점검합니다. PART 1~4의 개발환경에는 Docker가 필요하지 않습니다.

```powershell
git --version
python --version
uv --version
node --version
npm --version
psql --version
flutter doctor
```

```powershell
git clone https://github.com/aboutyu/book_sample.git
cd book_sample
```

### 2. PostgreSQL 준비

현재 백엔드 코드는 로컬 `postgres` 데이터베이스의 `book_sample` 스키마와 `test` 계정에 접속하도록 작성되어 있습니다. PostgreSQL 관리자 계정으로 `postgres` 데이터베이스에 접속한 뒤 다음 SQL을 실행합니다.

```sql
CREATE SCHEMA IF NOT EXISTS book_sample;
CREATE ROLE test LOGIN PASSWORD 'test';
GRANT CONNECT ON DATABASE postgres TO test;
GRANT USAGE, CREATE ON SCHEMA book_sample TO test;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA book_sample TO test;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA book_sample TO test;
ALTER ROLE test SET search_path = book_sample;
```

이미 `test` 역할이 있다면 `CREATE ROLE`은 다시 실행하지 말고 해당 계정의 접속 정보를 확인하세요. `test`/`test`는 현재 코드에 들어 있는 로컬 실습용 설정입니다. 환경변수 전환은 구현 예정입니다.

### 3. API 실행

새 PowerShell에서 저장소의 `backend` 폴더로 이동합니다.

```powershell
cd backend
uv sync
uv run --with sqlalchemy --with 'psycopg[binary]' uvicorn main:app --reload
```

현재 `main.py`가 사용하는 SQLAlchemy와 psycopg는 `pyproject.toml`에 아직 선언되어 있지 않아 위 명령에서 임시로 추가합니다. 의존성 선언이 정리되면 실행 방법도 갱신합니다.

- [API 응답](http://127.0.0.1:8000/): Hello World
- [API 문서](http://127.0.0.1:8000/docs): Swagger에서 요청 확인
- [DB 연결 확인](http://127.0.0.1:8000/db-check): 데이터베이스와 스키마 확인

DB 확인이 실패하면 PostgreSQL 서비스, 포트 `5432`, 계정과 스키마를 확인하세요.

### 4. 웹 실행

다른 터미널에서 실행합니다.

```powershell
cd frontend
npm install
npm run dev
```

터미널에 표시된 주소(기본 `http://localhost:5173`)에서 초기 화면을 확인합니다. `npm run build`로 빌드하고 `npm run lint`로 코드 검사를 실행할 수 있습니다.

### 5. 앱 실행

다른 터미널에서 실행합니다. 실행할 기기나 에뮬레이터가 준비되어 있어야 합니다.

```powershell
cd mobile
flutter pub get
flutter devices
flutter run
```

특정 기기에서 실행하려면 `flutter run -d <기기 ID>`를 사용합니다. 실행 중 `r`은 hot reload, `R`은 hot restart, `q`는 종료입니다.

## 앞으로 확인할 흐름

기본 샘플이 완성되면 PostgreSQL → FastAPI → React/Flutter 순으로 실행하고, 이름 저장과 날짜별 기록 및 그래프를 확인하고, 웹에서 등록한 테스트 기록이 앱에 보이는지, 앱에서 수정한 기록이 웹에 반영되는지 확인합니다. API 주소, 환경변수, 실행 순서와 정확한 버전은 구현 및 Windows 11 검증 후 보완합니다.

계획 중인 API 기본 경로는 `/backend/weight`, `/backend/food`이며 웹 화면 경로는 각각 `/frontend/weight`, `/frontend/food`입니다. 이름 저장용 API 경로는 아직 정해지지 않았습니다. 이 경로들은 구현 예정이며 현재 동작하지 않습니다. 상세 경로와 요청·응답 형식은 구현 후 문서화합니다. PART 5의 Docker 실습 DB는 직접 설치한 개발 DB와 분리하며, PART 6의 인증 확장 샘플은 기본 샘플과 변경 이력을 구분할 예정입니다.

## 작업지시서와 프롬프트

[작업지시서](prompt/작업지시서.md)에 프로젝트 범위, 경로와 코드 작성 원칙을 정리했습니다. [바이브코딩 프롬프트](prompt/바이브코딩-프롬프트.md)는 계획, 단계별 구현과 검증에 사용할 수 있습니다. UI는 기본 요소를 사용하고 API는 내장 기능으로 호출하며, 그래프에는 라이브러리를 사용합니다.

## 라이선스

예제 코드의 라이선스 정책은 출간 및 저장소 공개 범위에 맞추어 추후 공개합니다.
