-- Lead details and attribution for the Inbox Sweep access gate.
-- Run this before publishing the site change. The existing INSERT grant and policy cover the new columns.
ALTER TABLE public.inbox_sweep_access_requests
    ADD COLUMN role text CHECK (role IS NULL OR char_length(role) <= 60),
    ADD COLUMN marketing_consent boolean NOT NULL DEFAULT false,
    ADD COLUMN utm_source text CHECK (utm_source IS NULL OR char_length(utm_source) <= 200),
    ADD COLUMN utm_medium text CHECK (utm_medium IS NULL OR char_length(utm_medium) <= 200),
    ADD COLUMN utm_campaign text CHECK (utm_campaign IS NULL OR char_length(utm_campaign) <= 200),
    ADD COLUMN utm_content text CHECK (utm_content IS NULL OR char_length(utm_content) <= 200),
    ADD COLUMN referrer text CHECK (referrer IS NULL OR char_length(referrer) <= 2000),
    ADD COLUMN first_landing text CHECK (first_landing IS NULL OR char_length(first_landing) <= 2000);
