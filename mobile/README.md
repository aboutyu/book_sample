# Mobile — Flutter 앱

이 폴더는 healthy-day의 Flutter 네이티브 앱입니다. 이름을 입력하고 FastAPI를 통해 몸무게와 음식 기록을 날짜와 함께 등록·조회·수정·삭제합니다. 몸무게 변화는 fl_chart 그래프로 표시합니다.

```text
Flutter 앱 → HTTP 요청 → FastAPI → PostgreSQL
```

웹과 앱은 같은 API와 DB를 사용합니다. 같은 이름을 입력하면 같은 기록을 불러오지만 이름은 로그인이 아닙니다. 로컬 테스트 데이터만 사용하세요.

## 파일 구성

| 파일·폴더 | 역할 |
| --- | --- |
| `lib/main.dart` | 화면, API 요청, 기록 처리와 그래프 |
| `test/widget_test.dart` | 이름 입력 화면 테스트 |
| `pubspec.yaml`, `pubspec.lock` | Flutter 패키지와 잠금 정보 |
| `android/`, `ios/`, `windows/`, `macos/`, `linux/`, `web/` | Flutter가 생성한 플랫폼별 프로젝트 파일 |

API 호출에는 Dart의 `HttpClient`를 사용합니다. `dart:io`를 사용하므로 현재 앱은 Flutter 웹을 지원하지 않습니다. 플랫폼별 폴더가 있다는 것만으로 해당 플랫폼에서 실행이 검증된 것은 아닙니다.

## 실행

먼저 [Backend README](../backend/README.md)에 따라 DB와 API를 준비합니다. Flutter SDK와 실행할 기기 또는 에뮬레이터를 준비한 뒤, PowerShell에서 이 폴더를 기준으로 실행합니다.

```powershell
flutter doctor
flutter pub get
flutter devices
flutter run
```

특정 기기는 `flutter run -d <기기 ID>`로 선택합니다. 실행 중 `r`은 hot reload, `R`은 hot restart, `q`는 종료입니다.

앱의 API 주소 기본값은 Android 에뮬레이터에서 `http://10.0.2.2:18080`, 그 외 네이티브 환경에서 `http://127.0.0.1:18080`입니다. 시작 화면에서 주소를 수정할 수 있습니다. 에뮬레이터 또는 별도 기기에서 API에 접속할 때는 API 서버가 해당 기기의 요청을 받을 수 있어야 합니다. 실기기에서는 같은 로컬 네트워크의 PC 주소를 입력합니다. 자세한 실행 명령은 [프로젝트 README](../README.md#5-앱-실행)를 참고하세요.

## 확인 명령

```powershell
flutter analyze
flutter test
```

분석과 위젯 테스트는 실제 모바일 기기와 PostgreSQL 간 연결 검증을 대신하지 않습니다.
