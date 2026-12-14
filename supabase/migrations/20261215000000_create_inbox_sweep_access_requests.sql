CREATE TABLE public.inbox_sweep_access_requests (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    email text NOT NULL CHECK (
        email = lower(btrim(email))
        AND char_length(email) BETWEEN 3 AND 320
    ),
    first_name text CHECK (
        first_name IS NULL OR char_length(first_name) <= 120
    ),
    company text CHECK (
        company IS NULL OR char_length(company) <= 200
    ),
    team_size text CHECK (
        team_size IS NULL OR team_size IN ('1-10', '11-50', '51-200', '200+')
    ),
    created_at timestamptz NOT NULL DEFAULT now()
);

ALTER TABLE public.inbox_sweep_access_requests ENABLE ROW LEVEL SECURITY;

REVOKE ALL ON TABLE public.inbox_sweep_access_requests FROM PUBLIC, anon, authenticated;
GRANT INSERT ON TABLE public.inbox_sweep_access_requests TO anon, authenticated;

CREATE POLICY "site can request extension access"
    ON public.inbox_sweep_access_requests
    FOR INSERT
    TO anon, authenticated
    WITH CHECK (true);
