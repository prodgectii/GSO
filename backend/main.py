
import logging
import os
from pathlib import Path
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Literal

import httpx
import psycopg
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from psycopg.rows import dict_row

from .prompts import SYSTEM
from .security import (
    UnsafeSQL,
    validate_sql,
    validate_query_semantics,
)
from .sql_utils import extract_sql


load_dotenv(Path(__file__).resolve().with_name(".env"))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("gso")

DATABASE_URL = os.getenv("DATABASE_URL", "")
OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://127.0.0.1:11434",
).rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")

def read_int_env(name: str, default: int, minimum: int, maximum: int) -> int:
    raw_value = os.getenv(name, str(default))

    try:
        value = int(raw_value)
    except ValueError as exc:
        raise RuntimeError(
            f"Настройка {name} должна быть целым числом"
        ) from exc

    if not minimum <= value <= maximum:
        raise RuntimeError(
            f"Настройка {name} должна быть от {minimum} до {maximum}"
        )

    return value


MAX_ROWS = read_int_env("MAX_ROWS", 100, 1, 100)
MAX_TOKENS = read_int_env("MAX_TOKENS", 1200, 1, 4096)
MAX_HISTORY_MESSAGES = read_int_env("MAX_HISTORY_MESSAGES", 20, 1, 40)

CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:8000,http://127.0.0.1:8000",
    ).split(",")
    if origin.strip()
]

app = FastAPI(
    title="ГСО — аналитический ИИ-ассистент",
    version="1.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)


class ChatRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)
    chat_history: list[ChatMessage] = Field(default_factory=list, max_length=40)


class ChatResponse(BaseModel):
    question: str
    answer: str
    sql: str
    columns: list[str]
    rows: list[dict]
    row_count: int
    truncated: bool = False


class ModelResponseError(RuntimeError):
    pass


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "model": OLLAMA_MODEL,
    }


@app.get("/")
async def index():
    return FileResponse(
        os.path.join(
            os.path.dirname(__file__),
            "..",
            "widget",
            "demo.html",
        )
    )


@app.get("/widget.js")
async def widget():
    return FileResponse(
        os.path.join(
            os.path.dirname(__file__),
            "..",
            "widget",
            "widget.js",
        ),
        media_type="application/javascript",
    )


def json_value(value):
    """Convert database values into JSON-compatible values."""
    if isinstance(value, Decimal):
        if value == value.to_integral_value():
            return int(value)
        return float(value)

    if isinstance(value, (date, datetime)):
        return value.isoformat()

    return value


def format_number(value) -> str:
    """Format a numeric database value without changing its precision."""
    try:
        number = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return str(value)

    formatted = format(number, ",f")

    if "." in formatted:
        formatted = formatted.rstrip("0").rstrip(".")

    return formatted.replace(",", " ").replace(".", ",")


def exact_numeric_answer(
    question: str,
    rows: list[dict],
    columns: list[str],
) -> str | None:
    """
    Protect exact scalar numeric results from incorrect model paraphrasing.

    PostgreSQL is the source of truth for a one-row, one-column
    numeric aggregate such as COUNT(*) or SUM(...).
    """
    if len(rows) != 1 or len(columns) != 1:
        return None

    value = rows[0].get(columns[0])

    if value is None or isinstance(value, bool):
        return None

    try:
        Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return None

    formatted = format_number(value)
    column = columns[0].lower()

    if "count" in column or "object_count" in column:
        return f"По вашему запросу найдено {formatted}."

    if "financing" in column or "total" in column or "sum" in column:
        return (
            f"Результат расчёта: {formatted} рублей. "
            "Сумма получена непосредственно из данных PostgreSQL."
        )

    return (
        f"По вашему запросу получено значение: {formatted}. "
        "Значение рассчитано непосредственно по данным PostgreSQL."
    )


async def send_model_request(
    chat_history: list[ChatMessage],
) -> str:
    """Send the conversation to Ollama and check its response."""
    messages = [
        {
            "role": "system",
            "content": SYSTEM,
        }
    ]

    messages.extend(
        message.model_dump()
        for message in chat_history[-MAX_HISTORY_MESSAGES:]
    )

    try:
        async with httpx.AsyncClient(timeout=120) as client:
            response = await client.post(
                f"{OLLAMA_URL}/api/chat",
                json={
                    "model": OLLAMA_MODEL,
                    "stream": False,
                    "messages": messages,
                    "options": {
                        "temperature": 0,
                        "num_predict": MAX_TOKENS,
                    },
                },
            )

            response.raise_for_status()
            payload = response.json()

            message = payload["message"]
            finish_reason = (
                payload.get("finish_reason")
                or payload.get("done_reason")
            )

            if finish_reason == "length":
                raise ModelResponseError(
                    "Модель завершила ответ из-за ограничения длины"
                )

            if payload.get("done") is False:
                raise ModelResponseError(
                    "Модель не завершила генерацию корректно"
                )

            content = message["content"].strip()

            if not content:
                raise ModelResponseError(
                    "Модель вернула пустой ответ"
                )

            return content

    except ModelResponseError:
        raise

    except (
        httpx.HTTPError,
        KeyError,
        ValueError,
        TypeError,
    ) as exc:
        logger.warning("Ollama request failed: %s", exc)

        raise ModelResponseError(
            "Не удалось получить корректный ответ от локальной модели"
        ) from exc


COLUMN_LABELS = {
    "object_name": "Объект",
    "municipality": "Муниципалитет",
    "sector": "Сектор",
    "customer": "Заказчик",
    "contractor": "Подрядчик",
    "status": "Статус объекта",
    "start_date": "Дата начала работ",
    "contract_end_date": "Дата окончания контракта",
    "forecast_end_date": "Плановая дата завершения",
    "actual_end_date": "Фактическая дата завершения",
    "readiness_percent": "Готовность, %",
    "financing_plan": "План финансирования, руб.",
    "financing_fact": "Фактическое финансирование, руб.",
    "total_cost": "Общая стоимость объекта, руб.",
    "capacity_places": "Вместимость, мест",
    "delay_reason": "Причина задержки",
    "report_date": "Дата отчёта",
    "source_code": "Код источника",
    "district": "Район",
    "investment_type": "Тип инвестиций",
    "capacity_description": "Описание вместимости",
    "program_name": "Программа",
    "national_project": "Национальный проект",
    "financing_unit": "Единица измерения финансирования",
    "financing_status": "Статус финансирования",
    "financing_deviation_percent": "Отклонение финансирования, %",
    "deadline_status": "Статус сроков",
    "deadline_deviation_days": "Отклонение сроков, дней",
    "milestones_good": "Этапы без замечаний",
    "milestones_risk": "Этапы с риском",
    "milestones_bad": "Этапы с нарушениями",
    "milestones_early": "Этапы, выполненные досрочно",
    "milestones_status": "Статус выполнения этапов",
    "action_plan": "План действий",
    "latitude": "Широта",
    "longitude": "Долгота",
    "source_sheet": "Источник данных",
}


def records_word(count: int) -> str:
    """Return the correct Russian form of the word 'запись'."""
    last_two = count % 100
    last_digit = count % 10

    if 11 <= last_two <= 14:
        return "записей"
    if last_digit == 1:
        return "запись"
    if last_digit in (2, 3, 4):
        return "записи"
    return "записей"


async def generate_answer(
    question: str,
    sql: str,
    rows: list[dict],
    columns: list[str],
    truncated: bool = False,
) -> str:
    """Generate a natural-language answer from actual SQL results."""

    messages = [
        {
            "role": "system",
            "content": (
                "Ты аналитический ИИ-ассистент ГСО. "
                "Отвечай на русском языке, понятно, естественно и кратко. "
                "Твоя задача — сформировать итоговый ответ по результатам "
                "выполненного SQL-запроса PostgreSQL. "
                "Используй исключительно переданные результаты SQL. "
                "Не выдумывай объекты, даты, статусы, суммы и показатели. "
                "Не добавляй сведения, которых нет в результатах. "
                "ОБЯЗАТЕЛЬНОЕ ПРАВИЛО ДЛЯ ПРОГНОЗНЫХ ДАТ: "
                "Если в результатах присутствует forecast_end_date, "
                "всегда обозначай эту дату как прогнозную или планируемую. "
                "Используй формулировку «Прогнозная дата завершения: ...». "
                "Запрещено писать «завершится», «будет завершён» или представлять "
                "прогнозную дату как подтверждённый факт. "
                "Все числовые значения и денежные суммы копируй точно. "
                "Не округляй и не изменяй значения. "
                "Денежные суммы указаны в рублях, если вопрос или данные "
                "не указывают другую единицу измерения. "
                "Различай план финансирования, фактическое финансирование "
                "и общую стоимость объекта. "
                "Не смешивай статусы объекта и статусы контрольных точек. "
                "Если значение равно null, сообщай, что оно не указано. "
                "Если результатов нет, прямо сообщи, что данные не найдены. "
                "Если получено несколько строк, представь их в удобном "
                "для чтения списке или таблице, не пропуская строки. "
                "Не утверждай, что показаны первые записи в определённом "
                "порядке, если порядок явно не задан. "
                "Если truncated=true, обязательно сообщи, что показана "
                "только часть результатов. "
                "Не пересказывай SQL и не показывай технические детали, "
                "если пользователь об этом не просил."
            ),
        },
        {
            "role": "user",
            "content": (
                f"Вопрос пользователя: {question}\n"
                f"Выполненный SQL: {sql}\n"
                f"Названия столбцов: {columns}\n"
                f"Результаты PostgreSQL: {rows}\n"
                f"Результат ограничен (truncated): {truncated}\n\n"
                "Сформируй окончательный ответ пользователю на русском языке. "
                "Используй все подходящие строки результата. "
                "Точно сохраняй названия объектов, значения, даты и статусы."
            ),
        },
    ]

    try:
        async with httpx.AsyncClient(timeout=300) as client:
            response = await client.post(
                f"{OLLAMA_URL}/api/chat",
                json={
                    "model": OLLAMA_MODEL,
                    "stream": False,
                    "messages": messages,
                    "options": {
                        "temperature": 0,
                        "num_predict": MAX_TOKENS,
                    },
                },
            )

            response.raise_for_status()
            payload = response.json()

            finish_reason = (
                payload.get("finish_reason")
                or payload.get("done_reason")
            )

            if finish_reason == "length":
                raise ModelResponseError(
                    "Второй вызов Ollama завершился из-за ограничения длины"
                )

            if payload.get("done") is False:
                raise ModelResponseError(
                    "Второй вызов Ollama не завершил генерацию"
                )

            content = payload.get("message", {}).get("content", "").strip()

            if not content:
                raise ModelResponseError(
                    "Второй вызов Ollama вернул пустой ответ"
                )

            if truncated:
                content += (
                    "\n\nПоказана только часть результатов: "
                    f"не более {MAX_ROWS} строк."
                )

            return content

    except ModelResponseError:
        raise

    except Exception as exc:
        logger.exception(
            "Answer generation failed (exception type: %s)",
            type(exc).__name__,
        )

        raise ModelResponseError(
            "Не удалось сформировать ответ на основе результатов SQL"
        ) from exc


@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    if not DATABASE_URL:
        raise HTTPException(
            503,
            "DATABASE_URL не настроен",
        )

    history = req.chat_history[-MAX_HISTORY_MESSAGES:]

    if (
        not history
        or history[-1].role != "user"
        or history[-1].content != req.question
    ):
        history = [
            *history,
            ChatMessage(
                role="user",
                content=req.question,
            ),
        ]

    # Generate and validate SQL. Retry once if validation fails.
    sql = None
    raw = ""

    for attempt in range(2):
        model_history = history

        if attempt == 1:
            model_history = [
                *history,
                ChatMessage(
                    role="assistant",
                    content=raw,
                ),
                ChatMessage(
                    role="user",
                    content=(
                        "Предыдущий SQL не прошёл проверку безопасности "
                        "или соответствия вопросу.\n"
                        f"Причина отклонения: {last_error}\n"
                        f"Исходный вопрос: {req.question}\n\n"
                        "Исправь SQL с учётом причины отклонения. "
                        "Используй только разрешённые таблицы и столбцы. "
                        "Для поиска объектов по отрасли используй "
                        "construction_objects.sector, а не investment_type. "
                        "Для поиска просрочек обязательно используй "
                        "deadline_deviation_days > 0. "
                        "Для поиска наибольших опозданий сортируй по "
                        "deadline_deviation_days DESC. "
                        "Не вычисляй просрочку через разницу дат. "
                        "Для объектов без отклонения используй "
                        "deadline_deviation_days = 0. "
                        "Добавляй capacity_places IS NOT NULL только тогда, "
                        "когда вопрос касается вместимости объектов. "
                        "Не добавляй этот фильтр при анализе сроков. "
                        "Не добавляй JOIN, если он не нужен для ответа. "
                        "Верни только исправленный SQL без пояснений."
                    ),
                ),
            ]

        # First or second Ollama call.
        try:
            raw = await send_model_request(model_history)

        except ModelResponseError as exc:
            logger.warning("Model response rejected: %s", exc)

            raise HTTPException(
                502,
                str(exc),
            ) from exc

        # Extract and validate SQL.
        try:
            raw = extract_sql(raw)

            sql = validate_sql(
                raw,
                MAX_ROWS + 1,
            )

            sql = validate_query_semantics(
                req.question,
                sql,
            )

            logger.info(
                "SQL successfully validated on attempt %s",
                attempt + 1,
            )

            break

        except (UnsafeSQL, ValueError) as exc:
            last_error = str(exc)

            logger.warning(
                "Rejected model SQL (attempt %s/2): %s",
                attempt + 1,
                last_error,
            )

            if attempt == 1:
                raise HTTPException(
                    422,
                    "Модель не смогла сформировать корректный SQL "
                    "после повторной попытки. "
                    f"Причина: {last_error}",
                ) from exc

    # Execute SQL using a read-only database connection.
    try:
        with psycopg.connect(
            DATABASE_URL,
            row_factory=dict_row,
            connect_timeout=5,
        ) as connection:

            with connection.transaction():
                connection.execute(
                    "SET TRANSACTION READ ONLY"
                )

                connection.execute(
                    "SET LOCAL statement_timeout = '5000ms'"
                )

                connection.execute(
                    "SET LOCAL lock_timeout = '1000ms'"
                )

                with connection.cursor() as cursor:
                    cursor.execute(sql)

                    records = cursor.fetchall()

                    columns = [
                        column.name
                        for column in cursor.description
                    ]

    except psycopg.Error as exc:
        logger.warning(
            "SQL execution failed: %s; SQL: %s",
            exc,
            sql,
        )

        raise HTTPException(
            422,
            "SQL не удалось выполнить; попробуйте переформулировать вопрос",
        ) from exc

    # An extra row indicates that the result was truncated.
    truncated = len(records) > MAX_ROWS

    records = records[:MAX_ROWS]

    rows = [
        {
            key: json_value(value)
            for key, value in record.items()
        }
        for record in records
    ]

    # Second Ollama call: generate the natural-language answer.
    try:
        answer = await generate_answer(
            question=req.question,
            sql=sql,
            rows=rows,
            columns=columns,
            truncated=truncated,
        )

    except ModelResponseError as exc:
        logger.warning(
            "Answer generation rejected: %s",
            exc,
        )

        raise HTTPException(
            502,
            str(exc),
        ) from exc

    return ChatResponse(
        question=req.question,
        answer=answer,
        sql=sql,
        columns=columns,
        rows=rows,
        row_count=len(rows),
        truncated=truncated,
    )
