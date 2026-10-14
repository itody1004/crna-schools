ALTER TABLE public.site_data_pages_current
  ADD COLUMN IF NOT EXISTS source_file_path TEXT NULL,
  ADD COLUMN IF NOT EXISTS source_file_url TEXT NULL,
  ADD COLUMN IF NOT EXISTS source_file_sha256 TEXT NULL;

ALTER TABLE public.site_data_page_snapshots
  ADD COLUMN IF NOT EXISTS source_file_path TEXT NULL,
  ADD COLUMN IF NOT EXISTS source_file_url TEXT NULL,
  ADD COLUMN IF NOT EXISTS source_file_sha256 TEXT NULL;
