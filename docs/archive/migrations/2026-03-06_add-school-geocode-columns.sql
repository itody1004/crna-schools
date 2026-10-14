BEGIN;

ALTER TABLE core.schools
  ADD COLUMN IF NOT EXISTS latitude NUMERIC(9,6) NULL,
  ADD COLUMN IF NOT EXISTS longitude NUMERIC(9,6) NULL,
  ADD COLUMN IF NOT EXISTS geo_source TEXT NULL,
  ADD COLUMN IF NOT EXISTS geo_confidence TEXT NULL,
  ADD COLUMN IF NOT EXISTS geo_query TEXT NULL,
  ADD COLUMN IF NOT EXISTS geo_last_error TEXT NULL,
  ADD COLUMN IF NOT EXISTS geo_updated_at TIMESTAMPTZ NULL;

DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1
    FROM pg_constraint
    WHERE conname = 'ck_core_schools_latitude_range'
      AND conrelid = 'core.schools'::regclass
  ) THEN
    ALTER TABLE core.schools
      ADD CONSTRAINT ck_core_schools_latitude_range
      CHECK (latitude IS NULL OR (latitude >= -90 AND latitude <= 90));
  END IF;
END $$;

DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1
    FROM pg_constraint
    WHERE conname = 'ck_core_schools_longitude_range'
      AND conrelid = 'core.schools'::regclass
  ) THEN
    ALTER TABLE core.schools
      ADD CONSTRAINT ck_core_schools_longitude_range
      CHECK (longitude IS NULL OR (longitude >= -180 AND longitude <= 180));
  END IF;
END $$;

DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1
    FROM pg_constraint
    WHERE conname = 'ck_core_schools_geo_confidence'
      AND conrelid = 'core.schools'::regclass
  ) THEN
    ALTER TABLE core.schools
      ADD CONSTRAINT ck_core_schools_geo_confidence
      CHECK (geo_confidence IS NULL OR geo_confidence IN ('high', 'medium', 'low', 'unknown'));
  END IF;
END $$;

COMMIT;
