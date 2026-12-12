
import pytest
from backend.security import (
    validate_sql,
    validate_query_semantics,
    UnsafeSQL,
)


@pytest.mark.parametrize(
    "sql",
    [
        "DELETE FROM public.construction_objects",
        "SELECT * FROM pg_catalog.pg_class",
        "SELECT * FROM public.construction_objects; "
        "DROP TABLE public.construction_objects",
        "SELECT secret FROM public.construction_objects",
        "SELECT * FROM public.construction_objects "
        "JOIN public.construction_objects b ON true",
        "SELECT pg_sleep(10) FROM public.construction_objects",
    ],
)
def test_reject(sql):
    with pytest.raises(UnsafeSQL):
        validate_sql(sql)


def test_accept():
    assert "SELECT" in validate_sql(
        "SELECT object_name FROM public.construction_objects LIMIT 5"
    )


def test_reject_table_without_public_schema():
    with pytest.raises(UnsafeSQL):
        validate_sql(
            "SELECT object_name FROM construction_objects LIMIT 5"
        )


def test_industry_query_requires_sector():
    with pytest.raises(UnsafeSQL, match="sector"):
        validate_query_semantics(
            "Покажи объекты образования в Екатеринбурге",
            "SELECT object_name FROM public.construction_objects "
            "WHERE investment_type ILIKE '%образование%' LIMIT 5",
        )


def test_industry_query_rejects_investment_type():
    with pytest.raises(UnsafeSQL, match="investment_type"):
        validate_query_semantics(
            "Покажи объекты образования в Екатеринбурге",
            "SELECT object_name FROM public.construction_objects "
            "WHERE sector = 'Образование' "
            "AND investment_type = 'строительство' LIMIT 5",
        )


def test_industry_query_rejects_unnecessary_finance_join():
    with pytest.raises(UnsafeSQL, match="construction_finance"):
        validate_query_semantics(
            "Покажи объекты образования в Екатеринбурге",
            "SELECT o.object_name FROM public.construction_objects o "
            "JOIN public.construction_finance f "
            "ON o.source_code = f.source_code "
            "WHERE o.sector = 'Образование' LIMIT 5",
        )


def test_industry_query_accepts_sector():
    sql = (
        "SELECT object_name FROM public.construction_objects "
        "WHERE sector = 'Образование' LIMIT 5"
    )

    assert validate_query_semantics(
        "Покажи объекты образования в Екатеринбурге",
        sql,
    ) == sql


# Дополнительные проверки обычных запросов

def test_non_finance_query_rejects_finance_join():
    with pytest.raises(UnsafeSQL, match="construction_finance"):
        validate_query_semantics(
            "Сколько всего объектов в базе?",
            "SELECT COUNT(*) FROM public.construction_objects o "
            "JOIN public.construction_finance f "
            "ON o.source_code = f.source_code",
        )


def test_finance_query_accepts_finance_join():
    sql = (
        "SELECT SUM(f.total_plan) "
        "FROM public.construction_objects o "
        "JOIN public.construction_finance f "
        "ON o.source_code = f.source_code"
    )

    assert validate_query_semantics(
        "Какова общая сумма планового финансирования?",
        sql,
    ) == sql


def test_non_industry_query_without_finance_join_is_accepted():
    sql = (
        "SELECT COUNT(*) "
        "FROM public.construction_objects"
    )

    assert validate_query_semantics(
        "Сколько всего объектов в базе?",
        sql,
    ) == sql
def test_delay_query_requires_positive_deviation():
    with pytest.raises(UnsafeSQL, match="deadline_deviation_days"):
        validate_query_semantics(
            "Покажи объекты с наибольшим опозданием по срокам",
            "SELECT object_name FROM public.construction_objects "
            "WHERE forecast_end_date IS NOT NULL "
            "ORDER BY forecast_end_date DESC LIMIT 5",
        )


def test_delay_query_accepts_positive_deviation():
    sql = (
        "SELECT object_name, deadline_deviation_days "
        "FROM public.construction_objects "
        "WHERE deadline_deviation_days > 0 "
        "ORDER BY deadline_deviation_days DESC LIMIT 5"
    )

    assert validate_query_semantics(
        "Покажи объекты с наибольшим опозданием по срокам",
        sql,
    ) == sql


def test_no_deviation_query_requires_zero():
    with pytest.raises(UnsafeSQL, match="deadline_deviation_days"):
        validate_query_semantics(
            "Какие объекты идут без отклонения по срокам?",
            "SELECT object_name FROM public.construction_objects "
            "WHERE deadline_status = 'В срок' LIMIT 10",
        )


def test_capacity_ranking_requires_not_null():
    with pytest.raises(UnsafeSQL, match="capacity_places IS NOT NULL"):
        validate_query_semantics(
            "Покажи 3 объекта с наибольшей вместимостью",
            "SELECT object_name, capacity_places "
            "FROM public.construction_objects "
            "ORDER BY capacity_places DESC LIMIT 3",
        )


def test_capacity_ranking_accepts_not_null():
    sql = (
        "SELECT object_name, capacity_places "
        "FROM public.construction_objects "
        "WHERE capacity_places IS NOT NULL "
        "ORDER BY capacity_places DESC LIMIT 3"
    )

    assert validate_query_semantics(
        "Покажи 3 объекта с наибольшей вместимостью",
        sql,
    ) == sql