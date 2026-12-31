-- Run once on the existing PostgreSQL database after taking a backup.
-- Existing male records are mapped to 'ষাঁড়'; female records to 'গাভী'.
BEGIN;

ALTER TABLE cattle DROP CONSTRAINT IF EXISTS ck_cattle_gender;
ALTER TABLE cattle RENAME COLUMN gender TO cattle_type;

UPDATE cattle
SET cattle_type = CASE
    WHEN cattle_type = 'male' THEN 'ষাঁড়'
    WHEN cattle_type = 'female' THEN 'গাভী'
    ELSE cattle_type
END;

ALTER TABLE cattle
    ADD CONSTRAINT ck_cattle_type
    CHECK (cattle_type IN ('ষাঁড়', 'গাভী', 'বলদ'));

COMMIT;
