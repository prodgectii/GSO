
-- Безопасный импорт данных из CSV
BEGIN;

-- Временная таблица для загрузки CSV
CREATE TEMP TABLE construction_objects_import
(LIKE public.construction_objects INCLUDING DEFAULTS)
ON COMMIT DROP;

-- Загружаем CSV во временную таблицу
\copy construction_objects_import(id,object_name,municipality,sector,customer,contractor,status,start_date,contract_end_date,forecast_end_date,actual_end_date,readiness_percent,financing_plan,financing_fact,total_cost,capacity_places,delay_reason,report_date,source_code,district,investment_type,capacity_description,program_name,national_project,financing_unit,financing_status,financing_deviation_percent,deadline_status,deadline_deviation_days,milestones_good,milestones_risk,milestones_bad,milestones_early,milestones_status,action_plan,latitude,longitude,source_sheet) FROM 'sql/real_data.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8', NULL '');

-- Удаляем лишние пробелы в кодах объектов
UPDATE construction_objects_import
SET source_code = BTRIM(source_code);

-- Добавляем только новые уникальные объекты
INSERT INTO public.construction_objects
SELECT DISTINCT ON (source_code) *
FROM construction_objects_import
WHERE NOT EXISTS (
    SELECT 1
    FROM public.construction_objects existing
    WHERE BTRIM(existing.source_code) = construction_objects_import.source_code
)
ORDER BY source_code, id
ON CONFLICT DO NOTHING;

-- Проверяем итоговое количество объектов
SELECT COUNT(*) AS total_objects
FROM public.construction_objects;

COMMIT;

