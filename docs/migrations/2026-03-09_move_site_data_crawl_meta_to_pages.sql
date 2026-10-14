ALTER TABLE public.site_data_pages_current
  ADD COLUMN IF NOT EXISTS fetch_method TEXT NULL CHECK (
    fetch_method IS NULL OR fetch_method IN ('http_simple', 'http_headers', 'browser', 'manual')
  ),
  ADD COLUMN IF NOT EXISTS crawl_note TEXT NULL;

ALTER TABLE public.site_data_page_snapshots
  ADD COLUMN IF NOT EXISTS fetch_method TEXT NULL CHECK (
    fetch_method IS NULL OR fetch_method IN ('http_simple', 'http_headers', 'browser', 'manual')
  ),
  ADD COLUMN IF NOT EXISTS crawl_note TEXT NULL;

WITH target_pages AS (
  SELECT DISTINCT ON (p.program_id)
    p.id AS page_id,
    p.program_id
  FROM public.site_data_pages_current p
  ORDER BY p.program_id, p.is_seed DESC, p.created_at ASC, p.id ASC
),
program_meta AS (
  SELECT
    sdp.program_id,
    tp.page_id,
    jsonb_strip_nulls(
      jsonb_build_object(
        'preferred_discovery_method', sdp.preferred_discovery_method,
        'site_search_query_hint', sdp.site_search_query_hint,
        'site_profile_status', sdp.site_profile_status,
        'last_successful_fetch_method', sdp.last_successful_fetch_method
      )
    ) AS extra_meta,
    COALESCE(sdp.last_successful_fetch_method, sdp.preferred_fetch_method) AS fetch_method,
    sdp.site_profile_notes AS crawl_note
  FROM public.site_data_programs sdp
  JOIN target_pages tp
    ON tp.program_id = sdp.program_id
)
UPDATE public.site_data_pages_current dst
SET
  fetch_method = COALESCE(dst.fetch_method, pm.fetch_method),
  crawl_note = COALESCE(dst.crawl_note, pm.crawl_note),
  page_meta_json = COALESCE(dst.page_meta_json, '{}'::jsonb) || pm.extra_meta
FROM program_meta pm
WHERE dst.id = pm.page_id;

UPDATE public.site_data_pages_current
SET fetch_method = 'http_simple'
WHERE fetch_method IS NULL
  AND http_status IS NOT NULL;

UPDATE public.site_data_page_snapshots dst
SET
  fetch_method = COALESCE(dst.fetch_method, src.fetch_method),
  crawl_note = COALESCE(dst.crawl_note, src.crawl_note)
FROM public.site_data_pages_current src
WHERE dst.page_current_id = src.id
  AND (dst.fetch_method IS NULL OR dst.crawl_note IS NULL);

DROP INDEX IF EXISTS public.idx_site_data_programs_profile_status;

ALTER TABLE public.site_data_programs
  DROP COLUMN IF EXISTS preferred_fetch_method,
  DROP COLUMN IF EXISTS preferred_discovery_method,
  DROP COLUMN IF EXISTS site_profile_status,
  DROP COLUMN IF EXISTS last_successful_fetch_method,
  DROP COLUMN IF EXISTS last_http_status,
  DROP COLUMN IF EXISTS site_search_query_hint,
  DROP COLUMN IF EXISTS site_profile_notes,
  DROP COLUMN IF EXISTS last_site_crawled_at;
