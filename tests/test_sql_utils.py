import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

import pytest
from sql_utils import extract_sql


@pytest.mark.parametrize(
    "response, expected",
    [
        (
            "SELECT object_name FROM public.construction_objects",
            "SELECT object_name FROM public.construction_objects;",
        ),
        (
            "Вот ваш SQL:\n```sql\nSELECT object_name FROM public.construction_objects\n```",
            "SELECT object_name FROM public.construction_objects;",
        ),
        (
            "```sql\nSELECT COUNT(*) FROM public.construction_objects;\n```",
            "SELECT COUNT(*) FROM public.construction_objects;",
        ),
        (
            "Результат запроса:\nSELECT COUNT(*) FROM public.construction_objects;",
            "SELECT COUNT(*) FROM public.construction_objects;",
        ),
    ],
)
def test_extract_sql(response, expected):
    assert extract_sql(response) == expected


@pytest.mark.parametrize("response", ["", "   ", None])
def test_extract_sql_rejects_empty_response(response):
    with pytest.raises(ValueError):
        extract_sql(response)
