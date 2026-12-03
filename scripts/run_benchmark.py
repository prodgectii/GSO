import json
import time
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 180

QUESTIONS_FILE = Path("scripts/benchmark_questions.json")
RESULTS_FILE = Path("scripts/benchmark_results.json")
REPORT_FILE = Path("scripts/benchmark_results.md")


def save_results(results):
    RESULTS_FILE.write_text(
        json.dumps(results, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def main():
    questions = json.loads(QUESTIONS_FILE.read_text(encoding="utf-8"))
    results = []

    print(f"Всего вопросов для проверки: {len(questions)}")
    print("Начинаем тестирование...\n")

    for index, item in enumerate(questions, 1):
        question = item["question"]
        payload = {
            "question": question,
            "chat_history": [],
        }

        request = Request(
            f"{BASE_URL}/api/chat",
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        started = time.perf_counter()
        result = {
            "number": index,
            "category": item["category"],
            "question": question,
        }

        try:
            with urlopen(request, timeout=TIMEOUT) as response:
                body = json.loads(response.read().decode("utf-8"))
                result.update({
                    "http_status": response.status,
                    "success": response.status == 200,
                    "answer": body.get("answer"),
                    "sql": body.get("sql"),
                    "columns": body.get("columns"),
                    "rows": body.get("rows"),
                    "row_count": body.get("row_count"),
                    "truncated": body.get("truncated"),
                })

        except HTTPError as exc:
            result.update({
                "http_status": exc.code,
                "success": False,
                "error": exc.read().decode("utf-8", errors="replace"),
            })
        except (URLError, TimeoutError, ValueError) as exc:
            result.update({
                "http_status": None,
                "success": False,
                "error": str(exc),
            })

        result["duration_seconds"] = round(time.perf_counter() - started, 2)
        results.append(result)
        save_results(results)

        status = "OK" if result["success"] else "ОШИБКА"
        print(
            f"[{index}/{len(questions)}] {status} | "
            f"{result['category']} | {result['duration_seconds']} сек."
        )

    successful = sum(1 for item in results if item["success"])
    failed = len(results) - successful

    report = [
        "# Отчёт о тестировании ГСО-ассистента",
        "",
        f"Дата: {datetime.now().astimezone().isoformat(timespec='seconds')}",
        f"Всего вопросов: {len(results)}",
        f"Успешных HTTP-запросов: {successful}",
        f"Ошибок HTTP/API: {failed}",
        "",
        "> Успешный HTTP-ответ не гарантирует правильность результата. "
        "Числа и содержание ответов необходимо сверить с данными БД.",
        "",
    ]

    for item in results:
        report.extend([
            f"## {item['number']}. {item['question']}",
            "",
            f"Категория: {item['category']}",
            f"HTTP: {item.get('http_status')}",
            f"Время: {item['duration_seconds']} сек.",
            f"Успешный запрос: {'Да' if item['success'] else 'Нет'}",
            "",
        ])

        if item["success"]:
            report.extend([
                "**Ответ ассистента:**",
                "",
                str(item.get("answer", "")),
                "",
                "**SQL:**",
                "",
                "```sql",
                str(item.get("sql", "")),
                "```",
                "",
                f"Количество строк: {item.get('row_count')}",
                "",
                "**Результат SQL:**",
                "",
                "```json",
                json.dumps(item.get("rows"), ensure_ascii=False, indent=2),
                "```",
                "",
            ])
        else:
            report.extend([
                "**Ошибка:**",
                "",
                str(item.get("error", "Неизвестная ошибка")),
                "",
            ])

    REPORT_FILE.write_text("\n".join(report) + "\n", encoding="utf-8")

    print("\nТестирование завершено.")
    print(f"Успешных запросов: {successful}")
    print(f"Ошибок: {failed}")
    print(f"Результаты JSON: {RESULTS_FILE}")
    print(f"Отчёт Markdown: {REPORT_FILE}")


if __name__ == "__main__":
    main()
