import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
import pytest
from security import validate_sql, UnsafeSQL

@pytest.mark.parametrize('sql',["DELETE FROM public.construction_objects", "SELECT * FROM pg_catalog.pg_class", "SELECT * FROM public.construction_objects; DROP TABLE public.construction_objects", "SELECT secret FROM public.construction_objects", "SELECT * FROM public.construction_objects JOIN public.construction_objects b ON true", "SELECT pg_sleep(10) FROM public.construction_objects"])
def test_reject(sql):
 with pytest.raises(UnsafeSQL): validate_sql(sql)

def test_accept():
    assert 'SELECT' in validate_sql(
        'SELECT object_name FROM public.construction_objects LIMIT 5'
    )


def test_reject_table_without_public_schema():
    with pytest.raises(UnsafeSQL):
        validate_sql(
            "SELECT object_name FROM construction_objects LIMIT 5"
        )