import sqlglot
from sqlglot import exp


ALLOWED_COLUMNS = {
    'id',
    'object_name',
    'municipality',
    'sector',
    'customer',
    'contractor',
    'status',
    'start_date',
    'contract_end_date',
    'forecast_end_date',
    'actual_end_date',
    'readiness_percent',
    'financing_plan',
    'financing_fact',
    'total_cost',
    'capacity_places',
    'delay_reason',
    'report_date',
    'source_code',
    'district',
    'investment_type',
    'capacity_description',
    'program_name',
    'national_project',
    'financing_unit',
    'financing_status',
    'financing_deviation_percent',
    'deadline_status',
    'deadline_deviation_days',
    'milestones_good',
    'milestones_risk',
    'milestones_bad',
    'milestones_early',
    'milestones_status',
    'action_plan',
    'latitude',
    'longitude',
    'source_sheet'
}

# Forbid potentially dangerous or hard-to-audit syntax; SELECT is still executed read-only.
FORBIDDEN = (exp.Subquery, exp.Union, exp.With, exp.Command, exp.Insert,
             exp.Update, exp.Delete, exp.Create, exp.Drop, exp.Alter, exp.Join,
             exp.CTE, exp.Into, exp.Anonymous)

class UnsafeSQL(ValueError):
    pass

def validate_sql(sql: str, max_rows: int = 100) -> str:
    if not isinstance(sql, str) or len(sql) > 8000:
        raise UnsafeSQL('Некорректная длина SQL')
    try:
        statements = sqlglot.parse(sql.strip().rstrip(';'), read='postgres')
    except Exception as exc:
        raise UnsafeSQL('SQL не удалось разобрать') from exc
    if len(statements) != 1 or not isinstance(statements[0], exp.Select):
        raise UnsafeSQL('Разрешён только один SELECT')
    tree = statements[0]
    if any(isinstance(node, FORBIDDEN) for node in tree.walk()):
        raise UnsafeSQL('Запрещённая конструкция SQL')

    tables = list(tree.find_all(exp.Table))

    if (
        len(tables) != 1
        or tables[0].name.lower() != 'construction_objects'
        or (tables[0].db or '').lower() != 'public'
        or tables[0].catalog
    ):
        raise UnsafeSQL(
            'Разрешена только таблица public.construction_objects'
        )

    aliases = {a.alias.lower() for a in tree.expressions if isinstance(a, exp.Alias)}
    for col in tree.find_all(exp.Column):
        if col.name.lower() not in ALLOWED_COLUMNS | aliases:
            raise UnsafeSQL(f'Неизвестная колонка: {col.name}')
    for func in tree.find_all(exp.Func):
        # CASE WHEN is represented by sqlglot as exp.If.
        if isinstance(func, (exp.If, exp.Case)):
            continue
        # Explicitly permit only functions necessary for typical analytics.
        name = func.sql_name().upper() if hasattr(func, 'sql_name') else ''
        if name not in {'COUNT','SUM','AVG','MIN','MAX','COALESCE','NULLIF','GREATEST','ROUND','LOWER','UPPER','ABS','ILIKE','LIKE','EXTRACT','DATE_PART','CAST','TO_CHAR','AND','OR','NOT'}:
            raise UnsafeSQL(f'Функция не разрешена: {name}')
    limit = tree.args.get('limit')
    if limit:
        value = limit.expression
        if not isinstance(value, exp.Literal) or not value.is_int or not (1 <= int(value.this) <= max_rows):
            raise UnsafeSQL('LIMIT должен быть числом от 1 до заданного максимума')
    else:
        tree = tree.limit(max_rows)
    return tree.sql(dialect='postgres')
