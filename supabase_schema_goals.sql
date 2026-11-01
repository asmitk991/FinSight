create table if not exists public.financial_goals (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  name text not null,
  goal_type text not null default 'savings',
  target_amount numeric not null check (target_amount > 0),
  current_amount numeric not null default 0 check (current_amount >= 0),
  start_date date not null,
  deadline date not null,
  currency text not null default 'INR',
  status text not null default 'active',
  notes text,
  tracking_mode text not null default 'manual',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint financial_goals_valid_dates check (deadline > start_date)
);

alter table public.financial_goals enable row level security;
create policy "Users manage their own financial goals"
  on public.financial_goals for all
  using (auth.uid() = user_id)
  with check (auth.uid() = user_id);

alter table public.transactions add column if not exists transaction_fingerprint text;
create unique index if not exists transactions_user_fingerprint_idx
  on public.transactions(user_id, transaction_fingerprint)
  where transaction_fingerprint is not null;
