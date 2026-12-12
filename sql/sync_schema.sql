-- Безопасное расширение базы ГСО.
-- Существующая construction_objects не удаляется и не пересоздается.

BEGIN;

-- 1. Финансовая детализация по бюджетам и годам.
-- Все денежные значения хранятся в рублях.
-- NULL означает, что источник не предоставил значение.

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

-- 2. Контрольные точки объектов.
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

-- 3. Полный исходный JSON объекта.
-- Сохраняет поля, которые пока не представлены отдельными колонками.

CREATE TABLE IF NOT EXISTS public.construction_object_source (
    source_code TEXT PRIMARY KEY
        REFERENCES public.construction_objects(source_code)
        ON UPDATE CASCADE ON DELETE RESTRICT,

    payload JSONB NOT NULL,
    source_meta JSONB NOT NULL DEFAULT '{}'::jsonb,
    content_hash TEXT,
    fetched_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 4. Журнал синхронизаций.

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

-- Уточняем смысл статуса в существующей таблице.
COMMENT ON COLUMN public.construction_objects.status IS
    'Статус объекта из официального дашборда, например: В графике, Нарушение сроков';

COMMENT ON TABLE public.construction_finance IS
    'Финансовая детализация ГСО. Денежные значения хранятся в рублях; NULL означает отсутствие данных в источнике.';

COMMENT ON TABLE public.construction_milestones IS
    'Контрольные точки строительства из официального JSON ГСО. Исходные даты сохранены текстом.';

COMMENT ON TABLE public.construction_object_source IS
    'Полный исходный JSON каждого объекта ГСО для сохранения всех полей источника.';

COMMENT ON TABLE public.gso_sync_log IS
    'История попыток синхронизации с официальным дашбордом ГСО.';

-- Приложение с read-only доступом сможет читать новые данные.
GRANT SELECT ON
    public.construction_finance,
    public.construction_milestones,
    public.construction_object_source,
    public.gso_sync_log
TO gso_reader;

COMMIT;
