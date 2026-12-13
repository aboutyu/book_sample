# Backend 모델

이 폴더는 DB 테이블의 모양과 API에서 주고받는 데이터의 형식을 정의합니다. API의 실제 처리 코드는 [main.py](../main.py)에 있습니다.

| 파일 | 내용 |
| --- | --- |
| `base.py` | DB 테이블 모델이 공통으로 사용하는 `Base` |
| `person.py` | 이름을 저장하는 `Person`과 이름 입력·출력 모델 |
| `weight.py` | 몸무게를 저장하는 `Weight`와 몸무게 입력·출력 모델 |
| `food.py` | 음식을 저장하는 `Food`와 음식 입력·출력 모델 |
| `__init__.py` | `models` 폴더를 Python 패키지로 사용하는 파일 |

각 파일의 테이블 모델은 PostgreSQL에 저장할 항목을 정합니다. `Input` 모델은 요청 데이터를 확인하고, `Output` 모델은 응답에 `id`를 포함합니다. 몸무게와 음식의 `person_id`는 이름 테이블의 ID와 연결됩니다. 이름은 인증 수단이 아닙니다.

테이블 생성 및 API 실행 방법은 [Backend README](../README.md)를 참고하세요. 테이블 모델을 바꿔도 `create_tables.py`는 기존 테이블을 자동으로 변경하지 않습니다.
