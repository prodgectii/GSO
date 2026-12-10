

import sys
from pathlib import Path
from types import SimpleNamespace
from contextlib import nullcontext
from unittest.mock import AsyncMock, MagicMock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend import main
from fastapi.testclient import TestClient


client = TestClient(main.app)


def mock_database(monkeypatch, records=None):
    connection = MagicMock()
    connection.__enter__.return_value = connection
    connection.transaction.return_value = nullcontext()

    cursor = MagicMock()
    cursor.__enter__.return_value = cursor
    cursor.description = [SimpleNamespace(name="object_name")]
    cursor.fetchall.return_value = records if records is not None else []

    connection.cursor.return_value = cursor

    monkeypatch.setattr(
        main.psycopg,
        "connect",
        lambda *args, **kwargs: connection,
    )


def test_chat_success(monkeypatch):
    monkeypatch.setattr(main, "DATABASE_URL", "test_database")
    mock_database(monkeypatch)

    monkeypatch.setattr(
        main,
        "send_model_request",
        AsyncMock(
            return_value="SELECT object_name FROM public.construction_objects"
        ),
    )

    monkeypatch.setattr(
        main,
        "generate_answer",
        AsyncMock(return_value="Найдено 0 объектов."),
    )

    response = client.post(
        "/api/chat",
        json={"question": "Покажи список объектов"},
    )

    assert response.status_code == 200
    assert response.json()["answer"] == "Найдено 0 объектов."
    assert "SELECT" in response.json()["sql"]


def test_chat_rejects_delete(monkeypatch):
    monkeypatch.setattr(main, "DATABASE_URL", "test_database")

    monkeypatch.setattr(
        main,
        "send_model_request",
        AsyncMock(
            return_value="DELETE FROM public.construction_objects"
        ),
    )

    response = client.post(
        "/api/chat",
        json={"question": "Удали все объекты"},
    )

    assert response.status_code == 422


def test_delete_http_method_not_allowed():
    response = client.delete("/api/chat")

    assert response.status_code == 405


def test_chat_truncates_results_over_max_rows(monkeypatch):
    monkeypatch.setattr(main, "DATABASE_URL", "test_database")

    records = [
        {"object_name": f"Объект {i}"}
        for i in range(101)
    ]

    mock_database(monkeypatch, records)

    monkeypatch.setattr(
        main,
        "send_model_request",
        AsyncMock(
            return_value="SELECT object_name FROM public.construction_objects"
        ),
    )

    answer_mock = AsyncMock(
        return_value="Показана часть результатов."
    )
    monkeypatch.setattr(main, "generate_answer", answer_mock)

    response = client.post(
        "/api/chat",
        json={"question": "Покажи список объектов"},
    )

    assert response.status_code == 200
    assert response.json()["row_count"] == 100
    assert len(response.json()["rows"]) == 100
    assert response.json()["truncated"] is True
    assert answer_mock.await_args.kwargs["truncated"] is True

def test_chat_rejects_too_many_history_messages():
    messages = [
        {"role": "user", "content": "Проверка"}
        for _ in range(41)
    ]

    response = client.post(
        "/api/chat",
        json={
            "question": "Покажи список объектов",
            "chat_history": messages,
        },
    )

    assert response.status_code == 422
