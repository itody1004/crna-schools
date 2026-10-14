CREATE TABLE IF NOT EXISTS public.site_detail_prerequisites_v2 (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL REFERENCES public.school_programs(id) ON DELETE CASCADE,
  page_current_id UUID NULL REFERENCES public.site_data_pages_current(id) ON DELETE SET NULL,
  rule_no SMALLINT NOT NULL CHECK (rule_no >= 1),
  branch_no SMALLINT NOT NULL DEFAULT 1 CHECK (branch_no >= 1),
  row_no SMALLINT NOT NULL DEFAULT 1 CHECK (row_no >= 1),
  subject_key TEXT NULL,
  subject_form TEXT NULL CHECK (
    subject_form IN ('atomic_course', 'combined_course', 'combined_sequence', 'broad_requirement')
  ),
  display_label TEXT NOT NULL,
  tooltip_note TEXT NULL,
  requirement_level TEXT NOT NULL CHECK (
    requirement_level IN ('required', 'recommended', 'optional', 'not_required', 'unknown')
  ),
  min_credits NUMERIC(5,2) NULL,
  min_grade TEXT NULL,
  lab_required BOOLEAN NULL,
  recency_note TEXT NULL,
  equivalency_note TEXT NULL,
  note TEXT NULL,
  evidence_snippet TEXT NULL,
  source_url TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT ck_site_detail_prerequisites_v2_subject_presence CHECK (
    subject_key IS NOT NULL OR length(trim(display_label)) > 0
  ),
  CONSTRAINT uq_site_detail_prerequisites_v2_row
    UNIQUE NULLS NOT DISTINCT (program_id, rule_no, branch_no, row_no, subject_key, display_label, source_url)
);

CREATE INDEX IF NOT EXISTS idx_site_detail_prerequisites_v2_program_id
ON public.site_detail_prerequisites_v2 (program_id);

CREATE INDEX IF NOT EXISTS idx_site_detail_prerequisites_v2_page_current_id
ON public.site_detail_prerequisites_v2 (page_current_id);

CREATE INDEX IF NOT EXISTS idx_site_detail_prerequisites_v2_subject_key
ON public.site_detail_prerequisites_v2 (subject_key);

CREATE INDEX IF NOT EXISTS idx_site_detail_prerequisites_v2_rule_branch
ON public.site_detail_prerequisites_v2 (program_id, rule_no, branch_no, row_no);

DROP TRIGGER IF EXISTS trg_set_updated_at_site_detail_prerequisites_v2 ON public.site_detail_prerequisites_v2;
CREATE TRIGGER trg_set_updated_at_site_detail_prerequisites_v2
BEFORE UPDATE ON public.site_detail_prerequisites_v2
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();
