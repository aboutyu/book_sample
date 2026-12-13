# Frontend — React 웹

이 폴더는 브라우저에서 사용하는 healthy-day 화면입니다. 이름을 입력하면 FastAPI를 통해 저장된 기록을 불러오고, 몸무게와 음식을 날짜와 함께 등록·조회·수정·삭제합니다. 몸무게 변화는 Recharts 그래프로 표시합니다.

```text
브라우저의 React 화면 → fetch 요청 → FastAPI → PostgreSQL
```

이름 입력은 로그인이 아닙니다. 로컬 테스트 데이터만 사용하세요.

## 파일 구성

| 파일 | 역할 |
| --- | --- |
| `src/main.tsx` | React 앱을 화면에 연결 |
| `src/App.tsx` | 이름·기록 화면, API 요청과 몸무게 그래프 |
| `src/App.css`, `src/index.css` | 기본 화면 스타일 |
| `package.json`, `package-lock.json` | npm 패키지와 잠금 정보 |

웹은 React, TypeScript, Vite를 사용합니다. 그래프에는 Recharts를 사용하고 API는 브라우저 기본 `fetch`로 호출합니다.

## 실행

먼저 [Backend README](../backend/README.md)에 따라 DB와 API를 실행합니다. Node.js와 npm을 설치한 뒤, PowerShell에서 이 폴더를 기준으로 실행합니다.

```powershell
npm install
npm run dev
```

터미널에 표시되는 주소(기본 http://localhost:5173)를 엽니다. 몸무게 화면 경로는 `/frontend/weight`, 음식 화면 경로는 `/frontend/food`입니다. 화면 안의 링크로 이동하면 입력한 이름이 유지되며, 새로고침하면 이름을 다시 입력합니다.

API 주소는 `src/App.tsx`에 `http://127.0.0.1:18080/backend`로 적혀 있습니다. API 포트를 변경하면 이 주소도 수정하세요. API가 실행 중이고 브라우저에서 접근 가능한지 확인한 뒤 기록을 입력합니다.

## 확인 명령

```powershell
npm run build
npm run lint
```

각 명령은 배포용 파일 빌드와 코드 검사를 수행합니다. 전체 설치와 DB 준비는 [프로젝트 README](../README.md)를 참고하세요.
