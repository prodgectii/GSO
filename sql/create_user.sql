-- Пользователи и права доступа проекта ГСО.

BEGIN;

-- Пользователь аналитического API: только чтение.

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_roles WHERE rolname = 'gso_reader'
    ) THEN
        CREATE ROLE gso_reader LOGIN PASSWORD 'CHANGE_ME';
    END IF;
END
$$;

GRANT CONNECT ON DATABASE gso_db TO gso_reader;
GRANT USAGE ON SCHEMA public TO gso_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO gso_reader;

-- Пользователь автоматической синхронизации данных.

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_roles WHERE rolname = 'gso_sync'
    ) THEN
        CREATE ROLE gso_sync LOGIN PASSWORD 'CHANGE_ME';
    END IF;
END
$$;

GRANT CONNECT ON DATABASE gso_db TO gso_sync;
GRANT USAGE ON SCHEMA public TO gso_sync;

GRANT SELECT, INSERT, UPDATE
ON public.construction_objects,
   public.construction_finance,
   public.construction_milestones,
   public.construction_object_source,
   public.gso_sync_log
TO gso_sync;

GRANT USAGE, SELECT
ON ALL SEQUENCES IN SCHEMA public
TO gso_sync;

COMMIT;