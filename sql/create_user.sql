-- Создание пользователя только для чтения
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_roles WHERE rolname = 'gso_reader'
    ) THEN
        CREATE ROLE gso_reader LOGIN PASSWORD 'CHANGE_ME';
    END IF;
END
$$;

-- Разрешение на подключение
GRANT CONNECT ON DATABASE gso_db TO gso_reader;

-- Разрешение на использование схемы
GRANT USAGE ON SCHEMA public TO gso_reader;

-- Чтение существующих таблиц
GRANT SELECT ON ALL TABLES IN SCHEMA public TO gso_reader;

-- Чтение будущих таблиц
ALTER DEFAULT PRIVILEGES IN SCHEMA public
GRANT SELECT ON TABLES TO gso_reader;
