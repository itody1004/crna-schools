ALTER TABLE public.site_data_programs
ADD COLUMN IF NOT EXISTS english_requirement TEXT NULL CHECK (
  english_requirement IN ('required', 'preferred', 'conditional', 'not_required', 'unknown')
);

UPDATE public.site_data_programs p
SET english_requirement = CASE
  WHEN EXISTS (
    SELECT 1
    FROM public.site_detail_english_scores es
    WHERE es.program_id = p.program_id
  ) THEN 'conditional'
  WHEN EXISTS (
    SELECT 1
    FROM public.site_data_pages_current pc
    WHERE pc.program_id = p.program_id
      AND pc.is_active = TRUE
      AND (
        COALESCE(pc.normalized_text, '') ~* E'\\mTOEFL\\M'
        OR COALESCE(pc.normalized_text, '') ~* E'\\mIELTS\\M'
        OR COALESCE(pc.normalized_text, '') ~* E'\\mDuolingo\\M'
        OR COALESCE(pc.normalized_text, '') ~* E'\\mPTE\\M'
        OR COALESCE(pc.normalized_text, '') ~* 'english proficiency'
      )
  ) THEN 'conditional'
  ELSE 'unknown'
END
WHERE english_requirement IS NULL;
