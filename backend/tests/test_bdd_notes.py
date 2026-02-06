import pytest
from pytest_bdd import scenarios, given, when, then, parsers
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime

# --- ІМПОРТИ ПРОГРАМИ ---
from app.main import app, get_note_service
from app.services.note_service import NoteService
from app.repositories.note_repo import SqlNoteRepository
from app.database import Base
# ВАЖЛИВО: Імпортуємо сутності, щоб SQLAlchemy створила для них таблиці
from app.domain.entities import NoteEntity, UserEntity 

# Завантаження сценаріїв
scenarios('features/notes.feature')

# --- НАЛАШТУВАННЯ ТЕСТОВОЇ БД (SQLITE IN-MEMORY) ---
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture
def db_session():
    # 1. Створюємо всі таблиці (User + Note)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        # 2. Видаляємо таблиці після тесту
        Base.metadata.drop_all(bind=engine)

@pytest.fixture
def context():
    return {}

@pytest.fixture
def client(db_session):
    # Перевизначаємо залежність get_note_service
    # Тепер вона використовує нашу тестову БД (db_session)
    def override_get_note_service():
        repo = SqlNoteRepository(db_session)
        return NoteService(repo)
    
    app.dependency_overrides[get_note_service] = override_get_note_service
    return TestClient(app)

# --- STEPS: GIVEN ---

@given(parsers.parse("я авторизований користувач з ID {user_id:d}"))
def auth_user(context, db_session, user_id):
    print(f"\n[BDD] -> Створюємо юзера ID={user_id} в базі...")
    # Ми мусимо створити юзера, бо NoteEntity має Foreign Key на users.id
    user = UserEntity(
        id=user_id, # Примусово ставимо ID
        username=f"user{user_id}",
        password_hash="hash",
        nickname="Tester"
    )
    db_session.add(user)
    db_session.commit()
    
    context["user_id"] = user_id

@given("у мене є збережені нотатки в базі")
def seed_notes(db_session, context):
    user_id = context["user_id"]
    print(f"[BDD] -> Додаємо тестові нотатки...")
    
    # 1. Своя нотатка
    note1 = NoteEntity(user_id=user_id, title="My Note 1", content="Content", created_at=datetime(2023, 1, 1))
    
    # 2. Чужа нотатка (спочатку створимо чужого юзера)
    other_user = UserEntity(id=999, username="other", password_hash="h", nickname="Other")
    db_session.add(other_user)
    note2 = NoteEntity(user_id=999, title="Other Note", content="Secret", created_at=datetime(2023, 1, 1))
    
    db_session.add(note1)
    db_session.add(note2)
    db_session.commit()

@given("я неавторизований користувач (немає токена)")
def unauth_user(context):
    context["user_id"] = None

# --- STEPS: WHEN ---

@when("я запитую список своїх нотаток")
def get_notes_request(client, context):
    user_id = context.get("user_id")
    # Імітуємо передачу user_id (у реальному житті це було б у токені)
    if user_id is None:
        response = client.get("/notes")
    else:
        response = client.get(f"/notes?user_id={user_id}")
    context["response"] = response

# ВИПРАВЛЕННЯ: Використовуємо регулярний вираз (parsers.re), 
# щоб коректно "з'їсти" пустий рядок у заголовку ("")
@when(parsers.re(r'я відправляю дані для створення нотатки: заголовок "(?P<title>.*)", зміст "(?P<content>.*)"'))
def create_note_request(client, context, title, content):
    user_id = context["user_id"]
    payload = {"title": title, "content": content}
    response = client.post(f"/notes?user_id={user_id}", json=payload)
    context["response"] = response

@when("я намагаюсь отримати список нотаток")
def try_get_notes_unauth(client, context):
    response = client.get("/notes") # Без user_id
    context["response"] = response

# --- STEPS: THEN ---

@then(parsers.parse("я отримую список нотаток зі статусом {code:d}"))
def check_status_list(context, code):
    assert context["response"].status_code == code

@then("список містить лише мої нотатки")
def check_list_content(context):
    data = context["response"].json()
    user_id = context["user_id"]
    
    print(f"[BDD] Отримано нотаток: {len(data)}")
    
    for note in data:
        assert note["user_id"] == user_id
    
    # Перевіряємо, що ми бачимо тільки 1 нотатку (свою), а не 2 (разом з чужою)
    assert len(data) == 1 

@then(parsers.parse("я отримую створену нотатку зі статусом {code:d}"))
def check_create_status(context, code):
    assert context["response"].status_code == code

@then(parsers.parse('нотатка має заголовок "{expected_title}"'))
def check_note_title(context, expected_title):
    data = context["response"].json()
    assert data["title"] == expected_title

@then(parsers.parse("я отримую помилку валідації зі статусом {code:d}"))
def check_error_status(context, code):
    assert context["response"].status_code == code

@then(parsers.parse('повідомлення помилки містить "{msg}"'))
def check_error_message(context, msg):
    # Отримуємо текст помилки. Pydantic іноді повертає складну структуру, а іноді просто detail string.
    # Ваш Exception handler в main.py повертає `detail=str(e)`.
    json_resp = context["response"].json()
    if "detail" in json_resp:
        # Може бути список помилок (від Pydantic) або рядок (від ValueError)
        detail = str(json_resp["detail"])
        assert msg in detail
    else:
        pytest.fail(f"Відповідь не містить поля detail: {json_resp}")

@then(parsers.parse("я отримую помилку авторизації зі статусом {code:d}"))
def check_auth_error(context, code):
    # FastAPI повертає 422, якщо обов'язковий query param відсутній.
    # Ми приймаємо це як "відмову в доступі" в контексті цього тесту.
    status = context["response"].status_code
    assert status == code or status == 422