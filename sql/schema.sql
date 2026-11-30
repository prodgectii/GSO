-- GSO: one flat analytical table, based on supplied XLSX. PostgreSQL 14+.
-- WARNING: DROP existing demo table and data. Back up if needed.
BEGIN;
DROP TABLE IF EXISTS public.construction_objects;
CREATE TABLE public.construction_objects (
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
CREATE INDEX idx_gso_municipality ON public.construction_objects(municipality);
CREATE INDEX idx_gso_status ON public.construction_objects(status);
COMMENT ON TABLE public.construction_objects IS 'Одна строка = один уникальный ОКС из файла заказчика; неизвестные значения NULL';
COMMENT ON COLUMN public.construction_objects.financing_plan IS 'План из строки Всего, исходно млн руб, переведен в рубли';
COMMENT ON COLUMN public.construction_objects.financing_fact IS 'Факт из строки Всего, исходно млн руб, переведен в рубли';
COMMENT ON COLUMN public.construction_objects.contract_end_date IS 'Исходная колонка end_plan; трактовка как контрактного срока не подтверждена';
COMMENT ON COLUMN public.construction_objects.forecast_end_date IS 'Исходная колонка end_fact; трактовка как прогноза не подтверждена';
COMMENT ON COLUMN public.construction_objects.status IS 'Оценка объекта из листа Оценка, а не стадия строительства';
COMMIT;
