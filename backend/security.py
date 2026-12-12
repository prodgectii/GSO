
import sqlglot
from sqlglot import exp


TABLE_COLUMNS = {
    "construction_objects": {
        "id", "object_name", "municipality", "sector", "customer",
        "contractor", "status", "start_date", "contract_end_date",
        "forecast_end_date", "actual_end_date", "readiness_percent",
        "financing_plan", "financing_fact", "total_cost",
        "capacity_places", "delay_reason", "report_date", "source_code",
        "district", "investment_type", "capacity_description",
        "program_name", "national_project", "financing_unit",
        "financing_status", "financing_deviation_percent",
        "deadline_status", "deadline_deviation_days", "milestones_good",
        "milestones_risk", "milestones_bad", "milestones_early",
        "milestones_status", "action_plan", "latitude", "longitude",
        "source_sheet",
    },
    "construction_finance": {
        "source_code", "total_plan", "total_fact",
        "plan_fb", "plan_ob", "plan_mb",
        "fact_fb", "fact_ob", "fact_mb",
        "fact_2024", "fact_2025",
        "plan_fb_2026", "plan_ob_2026", "plan_mb_2026",
        "fact_fb_2026", "fact_ob_2026", "fact_mb_2026",
        "plan_fb_2027", "plan_ob_2027", "plan_mb_2027",
        "fact_fb_2027", "fact_ob_2027", "fact_mb_2027",
        "source_unit", "updated_at",
    },
    "construction_milestones": {
        "id", "source_code", "milestone_num", "name",
        "start_raw", "plan_raw", "fact_raw", "deviation",
        "status", "place", "raw_payload", "updated_at",
    },
    "construction_object_source": {
        "source_code", "payload", "source_meta",
        "content_hash", "fetched_at",
    },
    "gso_sync_log": {
        "id", "started_at", "completed_at", "status",
        "source_url", "source_updated_at", "dashboard_etag",
        "checkpoints_etag", "objects_received",
        "milestones_received", "objects_inserted",
        "objects_updated", "error_message", "details",
    },
}

# Для совместимости с кодом, который может использовать ALLOWED_COLUMNS.
ALLOWED_COLUMNS = TABLE_COLUMNS["construction_objects"]

ALLOWED_FUNCTIONS = {
    "COUNT", "SUM", "AVG", "MIN", "MAX",
    "COALESCE", "NULLIF", "GREATEST", "ROUND",
    "LOWER", "UPPER", "ABS", "EXTRACT",
    "DATE_PART", "CAST", "TO_CHAR",
    "ILIKE", "LIKE", "AND", "OR", "NOT",
}

# Конструкции, запрещённые независимо от используемых таблиц.
FORBIDDEN = (
    exp.Subquery,
    exp.Union,
    exp.With,
    exp.Command,
    exp.Insert,
    exp.Update,
    exp.Delete,
    exp.Create,
    exp.Drop,
    exp.Alter,
    exp.CTE,
    exp.Into,
    exp.Anonymous,
)

# Таблицы, которые разрешено соединять между собой.
JOINABLE_TABLES = {
    "construction_objects",
    "construction_finance",
    "construction_milestones",
    "construction_object_source",
}


class UnsafeSQL(ValueError):
    pass


def _get_table_alias(table):
    return table.alias_or_name.lower()


def _validate_join(join, joined_aliases, relation_map):
    """Разрешает JOIN только по source_code с уже подключённой таблицей."""

    if not isinstance(join.this, exp.Table):
        raise UnsafeSQL("Разрешено соединение только обычных таблиц")

    new_alias = _get_table_alias(join.this)

    if new_alias in joined_aliases:
        raise UnsafeSQL("Повторное использование псевдонима таблицы")

    if join.args.get("using"):
        raise UnsafeSQL("Используйте ON с явным сравнением source_code")

    if join.args.get("method"):
        raise UnsafeSQL("Метод JOIN не разрешён")

    if join.args.get("side") not in (None, "", "LEFT"):
        raise UnsafeSQL("Разрешены только INNER JOIN и LEFT JOIN")

    if join.args.get("kind") not in (None, "", "OUTER"):
        raise UnsafeSQL("Тип JOIN не разрешён")

    condition = join.args.get("on")

    if condition is None:
        raise UnsafeSQL("JOIN должен содержать условие ON")

    valid_link = False

    for equality in condition.find_all(exp.EQ):
        left = equality.this
        right = equality.expression

        if not isinstance(left, exp.Column):
            continue

        if not isinstance(right, exp.Column):
            continue

        if left.name.lower() != "source_code":
            continue

        if right.name.lower() != "source_code":
            continue

        left_alias = left.table.lower()
        right_alias = right.table.lower()

        if not left_alias or not right_alias:
            continue

        if left_alias == right_alias:
            continue

        if (
            left_alias == new_alias and right_alias in joined_aliases
        ) or (
            right_alias == new_alias and left_alias in joined_aliases
        ):
            valid_link = True
            break

    if not valid_link:
        raise UnsafeSQL(
            "Каждый JOIN должен связывать source_code новой "
            "таблицы с source_code уже подключённой таблицы"
        )

    joined_aliases.add(new_alias)
    relation_map[new_alias] = join.this.name.lower()


def validate_sql(sql: str, max_rows: int = 100) -> str:
    if not isinstance(sql, str) or not sql.strip() or len(sql) > 8000:
        raise UnsafeSQL("Некорректная длина SQL")

    try:
        statements = sqlglot.parse(
            sql.strip().rstrip(";"),
            read="postgres",
        )
    except Exception as exc:
        raise UnsafeSQL("SQL не удалось разобрать") from exc

    if len(statements) != 1 or not isinstance(statements[0], exp.Select):
        raise UnsafeSQL("Разрешён только один SELECT")

    tree = statements[0]

    if any(isinstance(node, FORBIDDEN) for node in tree.walk()):
        raise UnsafeSQL("Запрещённая конструкция SQL")

    # Запрещаем SELECT FOR UPDATE и другие блокировки строк.
    if tree.args.get("locks"):
        raise UnsafeSQL("Блокировки строк не разрешены")

    tables = list(tree.find_all(exp.Table))

    if not tables or len(tables) > len(TABLE_COLUMNS):
        raise UnsafeSQL("Недопустимое количество таблиц")

    relation_map = {}
    table_names = set()

    for table in tables:
        table_name = table.name.lower()

        if table_name not in TABLE_COLUMNS:
            raise UnsafeSQL(f"Таблица не разрешена: {table_name}")

        if (table.db or "").lower() != "public" or table.catalog:
            raise UnsafeSQL("Разрешены только таблицы схемы public")

        if table_name in table_names:
            raise UnsafeSQL("Повторное использование одной таблицы запрещено")

        table_names.add(table_name)

        alias = _get_table_alias(table)

        if alias in relation_map:
            raise UnsafeSQL("Псевдонимы таблиц должны быть уникальными")

        relation_map[alias] = table_name

    # FROM должен начинаться с одной обычной таблицы.
    from_clause = tree.args.get("from_")

    if from_clause is None or not isinstance(from_clause.this, exp.Table):
        raise UnsafeSQL("Некорректная конструкция FROM")

    if from_clause.expressions:
        raise UnsafeSQL("Перечисление таблиц через запятую запрещено")

    joins = tree.args.get("joins") or []

    if len(tables) != len(joins) + 1:
        raise UnsafeSQL("Обнаружено недопустимое соединение таблиц")

    if len(tables) > 1:
        if not table_names.issubset(JOINABLE_TABLES):
            raise UnsafeSQL(
                "Журнал синхронизации нельзя соединять с таблицами объектов"
            )

    joined_aliases = {_get_table_alias(from_clause.this)}

    for join in joins:
        _validate_join(join, joined_aliases, relation_map)

    # Псевдонимы выражений SELECT разрешены в ORDER BY.
    select_aliases = {
        item.alias.lower()
        for item in tree.expressions
        if isinstance(item, exp.Alias) and item.alias
    }

    # Проверяем каждую колонку с учётом её таблицы.
    for column in tree.find_all(exp.Column):
        column_name = column.name.lower()

        if column_name == "*":
            if column.table and column.table.lower() not in relation_map:
                raise UnsafeSQL("Неизвестный псевдоним таблицы")
            continue

        if column.table:
            alias = column.table.lower()

            if alias not in relation_map:
                raise UnsafeSQL(
                    f"Неизвестный псевдоним таблицы: {column.table}"
                )

            if column.db and column.db.lower() != "public":
                raise UnsafeSQL("Разрешена только схема public")

            actual_table = relation_map[alias]

            if column_name not in TABLE_COLUMNS[actual_table]:
                raise UnsafeSQL(
                    f"Колонка {column.name} отсутствует в таблице "
                    f"{actual_table}"
                )

        else:
            if column_name in select_aliases:
                continue

            matching_tables = [
                table_name
                for table_name in relation_map.values()
                if column_name in TABLE_COLUMNS[table_name]
            ]

            if len(matching_tables) == 0:
                raise UnsafeSQL(f"Неизвестная колонка: {column.name}")

            if len(matching_tables) > 1:
                raise UnsafeSQL(
                    f"Неоднозначная колонка: {column.name}. "
                    "Укажите псевдоним таблицы."
                )

    # Проверяем функции.
    for func in tree.find_all(exp.Func):
        if isinstance(func, (exp.If, exp.Case)):
            continue

        name = func.sql_name().upper()

        if name not in ALLOWED_FUNCTIONS:
            raise UnsafeSQL(f"Функция не разрешена: {name}")

    # Проверяем LIMIT.
    limit = tree.args.get("limit")

    if limit:
        value = limit.expression

        if (
            not isinstance(value, exp.Literal)
            or not value.is_int
            or not (1 <= int(value.this) <= max_rows)
        ):
            raise UnsafeSQL(
                "LIMIT должен быть числом от 1 до заданного максимума"
            )
    else:
        tree = tree.limit(max_rows)

    return tree.sql(dialect="postgres")


def validate_query_semantics(question: str, sql: str) -> str:
    """Проверяет соответствие SQL вопросу пользователя."""

    question_lower = question.casefold()

    industry_terms = (
        "отрасл", "образован", "спорт",
        "культур", "здравоохран", "безопасност",
    )

    finance_terms = (
        "финанс", "стоимост", "бюджет",
        "планов", "фактическ",
    )

    asks_about_industry = any(
        term in question_lower for term in industry_terms
    )
    asks_about_finance = any(
        term in question_lower for term in finance_terms
    )

    try:
        tree = sqlglot.parse_one(sql, read="postgres")
    except Exception as exc:
        raise UnsafeSQL("Не удалось проверить смысл SQL") from exc

    tables = {
        table.name.lower()
        for table in tree.find_all(exp.Table)
    }

    columns = {
        column.name.lower()
        for column in tree.find_all(exp.Column)
    }

    if "construction_finance" in tables and not asks_about_finance:
        raise UnsafeSQL(
            "Не добавляйте JOIN construction_finance, "
            "если вопрос не касается финансирования."
        )

    if asks_about_industry:
        if "sector" not in columns:
            raise UnsafeSQL(
                "Для поиска объектов по отрасли необходимо использовать "
                "construction_objects.sector"
            )

        if "investment_type" in columns:
            raise UnsafeSQL(
                "investment_type обозначает тип инвестиций, "
                "а не отрасль. Используйте sector."
            )

    # Проверка запросов об опозданиях и просрочках.
    asks_about_delay = any(
        term in question_lower
        for term in ("опоздан", "просроч")
    )

    if asks_about_delay:
        has_positive_deviation = any(
            isinstance(node.this, exp.Column)
            and node.this.name.lower() == "deadline_deviation_days"
            and isinstance(node.expression, exp.Literal)
            and not node.expression.is_string
            and float(node.expression.this) == 0
            for node in tree.find_all(exp.GT)
        )

        if "deadline_deviation_days" not in columns:
            raise UnsafeSQL(
                "Для анализа опозданий используйте "
                "deadline_deviation_days."
            )

        if not has_positive_deviation:
            raise UnsafeSQL(
                "Для поиска просрочек необходимо использовать "
                "deadline_deviation_days > 0."
            )

    # Проверка объектов без отклонения по срокам.
    asks_about_no_deviation = (
        "без отклон" in question_lower
        and "срок" in question_lower
    )

    if asks_about_no_deviation:
        has_zero_deviation = any(
            isinstance(node.this, exp.Column)
            and node.this.name.lower() == "deadline_deviation_days"
            and isinstance(node.expression, exp.Literal)
            and not node.expression.is_string
            and node.expression.this == "0"
            for node in tree.find_all(exp.EQ)
        )

        if not has_zero_deviation:
            raise UnsafeSQL(
                "Для поиска объектов без отклонения по срокам "
                "используйте deadline_deviation_days = 0."
            )

    # Проверка рейтинга по вместимости.
    asks_about_capacity = (
        "вместим" in question_lower
        and any(
            term in question_lower
            for term in ("наибольш", "максим", "топ", "самых")
        )
    )

    if asks_about_capacity:
        if "capacity_places" not in columns:
            raise UnsafeSQL(
                "Для рейтинга вместимости используйте capacity_places."
            )

        has_not_null_filter = any(
            isinstance(node.this, exp.Is)
            and isinstance(node.this.this, exp.Column)
            and node.this.this.name.lower() == "capacity_places"
            and isinstance(node.this.expression, exp.Null)
            for node in tree.find_all(exp.Not)
        )

        if not has_not_null_filter:
            raise UnsafeSQL(
                "Для рейтинга вместимости добавьте "
                "capacity_places IS NOT NULL."
            )

    return sql