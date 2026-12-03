-- Import via pgAdmin: Import/Export Data > Import, CSV, UTF8, Header ON, delimiter comma.
-- Columns must follow the order in real_data.csv; ID is included.
-- Before import execute schema.sql once in gso_db.
SELECT COUNT(*) FROM public.construction_objects;
