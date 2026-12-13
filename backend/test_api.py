import tempfile
import unittest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from main import Base, app, get_db

folder = tempfile.TemporaryDirectory()
engine = create_engine(f"sqlite:///{folder.name}/test.db")
TestSession = sessionmaker(bind=engine)


# 테스트용 데이터베이스 세션

def get_test_db():
    with TestSession() as db:
        yield db


app.dependency_overrides[get_db] = get_test_db
Base.metadata.create_all(engine)
client = TestClient(app)


class ApiTest(unittest.TestCase):
    def test_record_flow(self):
        # 이름 저장과 몸무게·음식 기록 검증
        person = client.post('/backend/person', json={'name': '하루'}).json()
        self.assertEqual(person, client.post('/backend/person', json={'name': ' 하루 '}).json())
        other = client.post('/backend/person', json={'name': '다른 이름'}).json()
        for path, field, value, changed in [('weight', 'kg', 70, 68), ('food', 'description', '밥', '과일')]:
            data = {'person_id': person['id'], 'recorded_on': '2026-12-12', field: value}
            created = client.post(f'/backend/{path}', json=data)
            self.assertEqual(created.status_code, 201)
            record_id = created.json()['id']
            self.assertEqual(len(client.get(f'/backend/{path}', params={'person_id': person['id']}).json()), 1)
            self.assertEqual(client.get(f'/backend/{path}', params={'person_id': other['id']}).json(), [])
            data[field] = changed
            self.assertEqual(client.put(f'/backend/{path}/{record_id}', json=data).json()[field], changed)
            self.assertEqual(client.get(f'/backend/{path}/{record_id}').status_code, 200)
            self.assertEqual(client.delete(f'/backend/{path}/{record_id}').status_code, 204)
            self.assertEqual(client.get(f'/backend/{path}/{record_id}').status_code, 404)
        self.assertEqual(client.post('/backend/person', json={'name': '  '}).status_code, 422)
        self.assertEqual(client.post('/backend/weight', json={'person_id': person['id'], 'recorded_on': 'bad', 'kg': -1}).status_code, 422)


if __name__ == '__main__':
    unittest.main()
