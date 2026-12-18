-- Intraday bars kept by the worker, one row per trading day, so the AI desk's model can train on more
-- than the 60 days of 5-minute bars Yahoo serves. The training job writes each day it has seen and reads
-- the archive back for older days (worker/thunderbot/ai/archive.py).
-- Same security model as every other table: RLS on, no policies, service-role access only.
create table if not exists public.bar_archive (
  day date primary key,
  created_at timestamptz not null default now(),
  interval_minutes integer not null default 5,
  symbols integer not null default 0,
  -- {"SYMBOL": [[minutes after 09:15, open, high, low, close, volume], ...], ...}
  bars jsonb not null
);
alter table public.bar_archive enable row level security;
revoke all on table public.bar_archive from anon, authenticated;
