import pytest
import sqlite3
import os
from registration.registration import (
    create_db,
    add_user,
    authenticate_user,
    display_users,
    user_choice,
    main,
)


@pytest.fixture(scope="module")
def setup_database():
    """Фикстура для настройки базы данных перед тестами и её очистки после."""
    create_db()
    yield
    try:
        os.remove('users.db')
    except (PermissionError, FileNotFoundError):
        pass


@pytest.fixture
def connection():
    """Фикстура для получения соединения с базой данных и его закрытия после теста."""
    conn = sqlite3.connect('users.db')
    yield conn
    conn.close()


def test_create_db(setup_database, connection):
    """Тест создания базы данных и таблицы пользователей."""
    cursor = connection.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users';")
    table_exists = cursor.fetchone()
    assert table_exists, "Таблица 'users' должна существовать в базе данных."


def test_add_new_user(setup_database, connection):
    """Тест добавления нового пользователя."""
    assert add_user('testuser', 'testuser@example.com', 'password123') is True
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username='testuser';")
    user = cursor.fetchone()
    assert user, "Пользователь должен быть добавлен в базу данных."


def test_add_existing_user(setup_database):
    """Тест добавления пользователя с существующим логином."""
    add_user('dupuser', 'dup1@example.com', 'pass1')
    assert add_user('dupuser', 'dup2@example.com', 'pass2') is False


def test_authenticate_user_success(setup_database):
    """Тест успешной аутентификации пользователя."""
    add_user('authuser', 'auth@example.com', 'secret123')
    assert authenticate_user('authuser', 'secret123') is True


def test_authenticate_nonexistent_user(setup_database):
    """Тест аутентификации несуществующего пользователя."""
    assert authenticate_user('ghost', '12345') is False


def test_authenticate_wrong_password(setup_database):
    """Тест аутентификации с неправильным паролем."""
    add_user('wrongpassuser', 'wp@example.com', 'correct')
    assert authenticate_user('wrongpassuser', 'incorrect') is False


def test_display_users(setup_database, capsys):
    """Тест отображения списка пользователей."""
    add_user('displayuser', 'display@example.com', '123')
    display_users()
    captured = capsys.readouterr()
    assert "Логин: displayuser, Электронная почта: display@example.com" in captured.out


def test_user_choice(monkeypatch):
    """Тест выбора действия пользователя."""
    monkeypatch.setattr('builtins.input', lambda _: '1')
    assert user_choice() == '1'


def test_main_auth_success(setup_database, monkeypatch, capsys):
    """Тест успешной авторизации через main()."""
    add_user('mainuser', 'main@example.com', 'mainpass')
    inputs = iter(['1', 'mainuser', 'mainpass'])
    monkeypatch.setattr('builtins.input', lambda _: next(inputs))
    main()
    assert "Авторизация успешна." in capsys.readouterr().out


def test_main_auth_fail(setup_database, monkeypatch, capsys):
    """Тест неудачной авторизации через main()."""
    inputs = iter(['1', 'mainuser', 'badpass'])
    monkeypatch.setattr('builtins.input', lambda _: next(inputs))
    main()
    assert "Неверный логин или пароль." in capsys.readouterr().out


def test_main_register(setup_database, monkeypatch):
    """Тест регистрации нового пользователя через main()."""
    inputs = iter(['2', 'reguser', 'reg@example.com', 'regpass'])
    monkeypatch.setattr('builtins.input', lambda _: next(inputs))
    main()
    assert authenticate_user('reguser', 'regpass') is True


def test_main_invalid_choice(setup_database, monkeypatch, capsys):
    """Тест неверного ввода в main()."""
    monkeypatch.setattr('builtins.input', lambda _: '9')
    main()
    assert "Неверный ввод." in capsys.readouterr().out