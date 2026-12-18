-- GSO: единая схема базы данных.
-- Источник данных: официальный дашборд https://sc.egov66.ru/gso
-- PostgreSQL 14+.
-- Создаются пять таблиц. Существующие данные не удаляются.

BEGIN;

-- 1. Основная таблица объектов капитального строительства.

CREATE TABLE IF NOT EXISTS public.construction_objects (
    id BIGINT PRIMARY KEY,
    object_name TEXT NOT NULL,
    municipality TEXT NOT NULL,
    sector TEXT,
    customer TEXT,
    contractor TEXT,
    status TEXT,
    start_date DATE,
    contract_end_date DATE,
    forecast_end_date DATE,
    actual_end_date DATE,
    readiness_percent NUMERIC(5,2),
    financing_plan NUMERIC(20,2),
    financing_fact NUMERIC(20,2),
    total_cost NUMERIC(20,2),
    capacity_places INTEGER,
    delay_reason TEXT,
    report_date DATE,
    source_code TEXT UNIQUE NOT NULL,
    district TEXT,
    investment_type TEXT,
    capacity_description TEXT,
    program_name TEXT,
    national_project TEXT,
    financing_unit TEXT,
    financing_status TEXT,
    financing_deviation_percent NUMERIC(10,2),
    deadline_status TEXT,
    deadline_deviation_days NUMERIC(10,2),
    milestones_good INTEGER,
    milestones_risk INTEGER,
    milestones_bad INTEGER,
    milestones_early INTEGER,
    milestones_status TEXT,
    action_plan TEXT,
    latitude NUMERIC(10,7),
    longitude NUMERIC(10,7),
    source_sheet TEXT,
    CHECK (readiness_percent IS NULL OR readiness_percent BETWEEN 0 AND 100),
    CHECK (financing_plan IS NULL OR financing_plan >= 0),
    CHECK (financing_fact IS NULL OR financing_fact >= 0)
);

CREATE INDEX IF NOT EXISTS idx_gso_municipality
    ON public.construction_objects(municipality);

CREATE INDEX IF NOT EXISTS idx_gso_status
    ON public.construction_objects(status);

COMMENT ON TABLE public.construction_objects IS
    'Одна строка = один уникальный ОКС из официального дашборда ГСО; неизвестные значения NULL';

COMMENT ON COLUMN public.construction_objects.financing_plan IS
    'План из строки Всего, исходно млн руб, переведен в рубли';

COMMENT ON COLUMN public.construction_objects.financing_fact IS
    'Факт из строки Всего, исходно млн руб, переведен в рубли';

COMMENT ON COLUMN public.construction_objects.contract_end_date IS
    'Исходная колонка end_plan; трактовка как контрактного срока не подтверждена';

COMMENT ON COLUMN public.construction_objects.forecast_end_date IS
    'Исходная колонка end_fact; трактовка как прогноза не подтверждена';

COMMENT ON COLUMN public.construction_objects.status IS
    'Статус объекта из официального дашборда, например: В графике, Нарушение сроков';


-- 2. Финансовая детализация по бюджетам и годам.
-- Денежные значения хранятся в рублях. NULL означает отсутствие данных.

CREATE TABLE IF NOT EXISTS public.construction_finance (
    source_code TEXT PRIMARY KEY
        REFERENCES public.construction_objects(source_code)
        ON UPDATE CASCADE ON DELETE RESTRICT,

    total_plan NUMERIC(20,2),
    total_fact NUMERIC(20,2),

    plan_fb NUMERIC(20,2),
    plan_ob NUMERIC(20,2),
    plan_mb NUMERIC(20,2),

    fact_fb NUMERIC(20,2),
    fact_ob NUMERIC(20,2),
    fact_mb NUMERIC(20,2),

    fact_2024 NUMERIC(20,2),
    fact_2025 NUMERIC(20,2),

    plan_fb_2026 NUMERIC(20,2),
    plan_ob_2026 NUMERIC(20,2),
    plan_mb_2026 NUMERIC(20,2),

    fact_fb_2026 NUMERIC(20,2),
    fact_ob_2026 NUMERIC(20,2),
    fact_mb_2026 NUMERIC(20,2),

    plan_fb_2027 NUMERIC(20,2),
    plan_ob_2027 NUMERIC(20,2),
    plan_mb_2027 NUMERIC(20,2),

    fact_fb_2027 NUMERIC(20,2),
    fact_ob_2027 NUMERIC(20,2),
    fact_mb_2027 NUMERIC(20,2),

    source_unit TEXT,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE public.construction_finance IS
    'Финансовая детализация ГСО. Денежные значения хранятся в рублях; NULL означает отсутствие данных в источнике.';


-- 3. Контрольные точки объектов.
-- Исходные даты сохраняются текстом без изменения формата.

CREATE TABLE IF NOT EXISTS public.construction_milestones (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    source_code TEXT NOT NULL
        REFERENCES public.construction_objects(source_code)
        ON UPDATE CASCADE ON DELETE RESTRICT,

    milestone_num INTEGER NOT NULL,
    name TEXT,
    start_raw TEXT,
    plan_raw TEXT,
    fact_raw TEXT,
    deviation TEXT,
    status TEXT,
    place TEXT,

    raw_payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_construction_milestone
        UNIQUE (source_code, milestone_num)
);

CREATE INDEX IF NOT EXISTS idx_milestones_source_code
    ON public.construction_milestones(source_code);

CREATE INDEX IF NOT EXISTS idx_milestones_status
    ON public.construction_milestones(status);

COMMENT ON TABLE public.construction_milestones IS
    'Контрольные точки строительства из официального JSON ГСО. Исходные даты сохранены текстом.';


-- 4. Полный исходный JSON объекта.

CREATE TABLE IF NOT EXISTS public.construction_object_source (
    source_code TEXT PRIMARY KEY
        REFERENCES public.construction_objects(source_code)
        ON UPDATE CASCADE ON DELETE RESTRICT,

    payload JSONB NOT NULL,
    source_meta JSONB NOT NULL DEFAULT '{}'::jsonb,
    content_hash TEXT,
    fetched_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE public.construction_object_source IS
    'Полный исходный JSON каждого объекта ГСО для сохранения всех полей источника.';


-- 5. Журнал синхронизаций.

CREATE TABLE IF NOT EXISTS public.gso_sync_log (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMPTZ,

    status TEXT NOT NULL
        CHECK (status IN ('running', 'success', 'failed', 'skipped')),

    source_url TEXT,
    source_updated_at TIMESTAMPTZ,
    dashboard_etag TEXT,
    checkpoints_etag TEXT,

    objects_received INTEGER,
    milestones_received INTEGER,
    objects_inserted INTEGER,
    objects_updated INTEGER,

    error_message TEXT,
    details JSONB NOT NULL DEFAULT '{}'::jsonb
);

CREATE INDEX IF NOT EXISTS idx_gso_sync_log_started_at
    ON public.gso_sync_log(started_at DESC);

COMMENT ON TABLE public.gso_sync_log IS
    'История попыток синхронизации с официальным дашбордом ГСО.';

COMMIT;
