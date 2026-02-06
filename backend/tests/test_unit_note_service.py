import pytest
from unittest.mock import MagicMock
from datetime import datetime, timedelta
from app.services.note_service import NoteService
from app.domain.models import NoteCreate, NoteUpdate, Note

# --- SETUP (Mocking) ---

@pytest.fixture
def mock_repo():
    # Створюємо фейковий репозиторій (аналог Moq)
    return MagicMock()

@pytest.fixture
def note_service(mock_repo):
    return NoteService(mock_repo)

# --- TEST CASES ---

def test_get_user_notes_sorting(note_service, mock_repo):
    print("\n[UNIT] Тест: Отримання списку нотаток із сортуванням")
    
    # Arrange: Готуємо дані (стара і нова нотатка)
    user_id = 1
    old_note = Note(id=1, user_id=1, title="Old", content="C", created_at=datetime(2020, 1, 1))
    new_note = Note(id=2, user_id=1, title="New", content="C", created_at=datetime(2023, 1, 1))
    
    # Налаштовуємо мок: репозиторій повертає їх у довільному порядку
    mock_repo.get_all_by_user.return_value = [old_note, new_note]
    
    # Act: Викликаємо сервіс
    print("       Виклик service.get_user_notes()...")
    result = note_service.get_user_notes(user_id)
    
    # Assert: Перевіряємо, що сервіс відсортував їх (New -> Old)
    assert result[0].title == "New"
    assert result[1].title == "Old"
    print("       [OK] Нотатки відсортовані коректно (нові зверху).")
    
    # Verify: Перевіряємо, що метод репозиторію був викликаний
    mock_repo.get_all_by_user.assert_called_once_with(user_id)

def test_create_note_success(note_service, mock_repo):
    print("\n[UNIT] Тест: Успішне створення нотатки")
    user_id = 1
    data = NoteCreate(title="Test Note", content="Test Content")
    
    # Налаштовуємо мок create
    mock_repo.create.side_effect = lambda x: x # Повертає те, що передали
    
    result = note_service.create_note(user_id, data)
    
    assert result.title == "Test Note"
    assert result.user_id == user_id
    # Перевіряємо, що created_at встановився
    assert isinstance(result.created_at, datetime)
    print("       [OK] Нотатку створено і передано в репозиторій.")

def test_create_note_validation_empty_title(note_service):
    print("\n[UNIT] Тест: Валідація (порожній заголовок)")
    data = NoteCreate(title="", content="Content")
    
    with pytest.raises(ValueError) as exc:
        note_service.create_note(1, data)
    
    assert "Note title is required" in str(exc.value)
    print("       [OK] Отримано ValueError при порожньому заголовку.")

def test_update_note_success(note_service, mock_repo):
    print("\n[UNIT] Тест: Успішне оновлення нотатки")
    user_id = 1
    note_id = 10
    update_data = NoteUpdate(title="Updated Title", content="Updated Content")
    
    # Імітуємо, що нотатка існує в базі
    existing_note = Note(id=10, user_id=1, title="Old", content="Old", created_at=datetime.now())
    mock_repo.get_by_id.return_value = existing_note
    
    note_service.update_note(user_id, note_id, update_data)
    
    # Перевіряємо, що викликався update з новими даними
    assert existing_note.title == "Updated Title"
    assert existing_note.updated_at is not None
    mock_repo.update.assert_called_once()
    print("       [OK] Нотатку оновлено.")

def test_update_note_not_found_or_wrong_owner(note_service, mock_repo):
    print("\n[UNIT] Тест: Помилка - нотатка не знайдена або чужа")
    user_id = 1
    
    # Сценарій 1: Репозиторій повертає None
    mock_repo.get_by_id.return_value = None
    with pytest.raises(ValueError) as exc:
        note_service.update_note(user_id, 999, NoteUpdate(title="T", content="C"))
    assert "Note not found" in str(exc.value)
    
    # Сценарій 2: Нотатка є, але чужа (user_id=2)
    foreign_note = Note(id=5, user_id=2, title="F", content="F", created_at=datetime.now())
    mock_repo.get_by_id.return_value = foreign_note
    
    with pytest.raises(ValueError) as exc:
        note_service.update_note(user_id, 5, NoteUpdate(title="T", content="C"))
    
    print("       [OK] Доступ до чужої/неіснуючої нотатки заборонено.")

def test_delete_note_success(note_service, mock_repo):
    print("\n[UNIT] Тест: Успішне видалення")
    existing_note = Note(id=1, user_id=1, title="T", content="C", created_at=datetime.now())
    mock_repo.get_by_id.return_value = existing_note
    
    note_service.delete_note(user_id=1, note_id=1)
    
    mock_repo.delete.assert_called_once_with(existing_note)
    print("       [OK] Метод delete викликано.")