create table if not exists counts (
  id bigint generated always as identity primary key,
  created_at timestamptz default now(),
  camera text not null,
  mode text not null,          -- line | static
  total_in int default 0,
  total_out int default 0,
  current int default 0        -- จำนวนในภาพตอนนี้
);
alter table counts enable row level security;
-- ให้ dashboard (anon key) อ่านได้อย่างเดียว; ฝั่งนับใช้ service key เขียน
create policy "public read" on counts for select using (true);
