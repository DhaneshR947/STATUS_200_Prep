-- ======================================================================
-- STATUS 200 — Demo data (pure SQL version)
--   ~100 users + 500 incidents + analyses + sample conversations.
--   Idempotent: does nothing if the demo admin already exists.
--   Logins:  admin@status200.dev / admin123    userN@status200.dev / demo12345
--
--   Uses the DEFAULT pack's (community_safety) categories. If you switch packs,
--   prefer the Python seeder (scripts/seed.py) which reads ACTIVE_PACK.
--
--   Run:  psql "$DATABASE_URL" -f scripts/seed.sql
--         (or: docker compose exec postgres psql -U status200 -d status200 -f -)
-- ======================================================================
DO $$
DECLARE
    v_min_user INTEGER;
    v_cnt      INTEGER;
BEGIN
    IF EXISTS (SELECT 1 FROM users WHERE email = 'admin@status200.dev') THEN
        RAISE NOTICE 'Demo data already present — skipping seed.';
        RETURN;
    END IF;

    -- ---- admin ----
    INSERT INTO users (email, full_name, hashed_password, role, is_active, created_at)
    VALUES (
        'admin@status200.dev', 'Demo Admin',
        '$pbkdf2-sha256$29000$c3RhdHVzMjAwYWRtaW5zbA$HZnJHsB9DbqNzTwunCf8MzhOg3VjnBwzDPfmO4NBTCE',
        'admin', TRUE, now() - INTERVAL '90 days'
    );

    -- ---- 100 users ----
    INSERT INTO users (email, full_name, hashed_password, role, is_active, created_at)
    SELECT
        'user' || g || '@status200.dev',
        (ARRAY['Aisha','Liam','Noah','Priya','Mia','Kofi','Sofia','Wei','Aria','Diego',
               'Yara','Omar','Lena','Ravi','Zoe'])[1 + (g % 15)]
          || ' ' ||
        (ARRAY['Okafor','Smith','Patel','Garcia','Nguyen','Mensah','Rossi','Khan','Johnson',
               'Mwangi','Silva','Haddad','Sharma','Park','Costa'])[1 + ((g * 7) % 15)],
        '$pbkdf2-sha256$29000$c3RhdHVzMjAwZGVtb3NsbA$MJr20jBqb2Tn7rGmzBmeMM8AHm7LDnXpPiywvP/QIJY',
        CASE WHEN g <= 8 THEN 'responder' ELSE 'user' END,
        TRUE,
        now() - ((random() * 90)::int || ' days')::interval
    FROM generate_series(1, 100) AS g;

    SELECT min(id), count(*) INTO v_min_user, v_cnt FROM users;

    -- ---- 500 incidents ----
    INSERT INTO incidents (
        reporter_id, title, description, category, severity, status,
        location, latitude, longitude, is_anonymous, created_at, updated_at
    )
    SELECT
        CASE WHEN gr.anon < 0.15 THEN NULL
             ELSE (v_min_user + floor(random() * v_cnt))::int END,
        lk.cats[gr.cat_i] || ' reported near ' || lk.places[gr.place_i],
        'A community member reported a ' || lower(lk.cats[gr.cat_i])
            || ' issue near ' || lk.places[gr.place_i] || '.',
        lk.cats[gr.cat_i],
        CASE WHEN gr.sevr < 0.35 THEN 'low'
             WHEN gr.sevr < 0.70 THEN 'medium'
             WHEN gr.sevr < 0.92 THEN 'high'
             ELSE 'critical' END,
        CASE WHEN gr.statr < 0.30 THEN 'open'
             WHEN gr.statr < 0.45 THEN 'triaged'
             WHEN gr.statr < 0.60 THEN 'in_progress'
             WHEN gr.statr < 0.90 THEN 'resolved'
             ELSE 'closed' END,
        lk.places[gr.place_i],
        lk.lats[gr.city_i] + (random() - 0.5) * 0.1,
        lk.lngs[gr.city_i] + (random() - 0.5) * 0.1,
        gr.anon < 0.15,
        now() - ((random() * 60)::int || ' days')::interval,
        now() - ((random() * 60)::int || ' days')::interval
    FROM generate_series(1, 500) AS g
    CROSS JOIN (
        SELECT
            ARRAY['Suspicious activity','Vandalism','Theft','Infrastructure hazard',
                  'Noise/disturbance','Traffic hazard','Public health','Other'] AS cats,
            ARRAY['Maple Street','Riverside Park','Central Market','Station Road',
                  'Hillview Estate','Oak Avenue','the bus terminal','Lakeside Drive',
                  'the community centre','Sunrise Apartments','Green Valley','Harbour Lane',
                  'the high school','Unity Square','North Bridge'] AS places,
            ARRAY[-33.918, 40.713, 51.507, 1.352, -26.204, 28.613, -23.551, 6.524]::float[] AS lats,
            ARRAY[18.423, -74.006, -0.128, 103.820, 28.047, 77.209, -46.633, 3.379]::float[] AS lngs
    ) AS lk
    CROSS JOIN LATERAL (
        SELECT
            random() AS anon, random() AS sevr, random() AS statr,
            1 + floor(random() * 8)::int  AS cat_i,
            1 + floor(random() * 15)::int AS place_i,
            1 + floor(random() * 8)::int  AS city_i
    ) AS gr;

    -- ---- analyses (one per incident) ----
    INSERT INTO analyses (
        incident_id, category, severity, confidence, summary,
        recommended_actions, provider, model, created_at
    )
    SELECT
        i.id, i.category, i.severity,
        round((0.70 + random() * 0.27)::numeric, 2),
        'Automated triage classified this as ''' || i.category || ''' with '
            || i.severity || ' severity. Recommend follow-up by the assigned team.',
        ('["' ||
            CASE i.severity
                WHEN 'critical' THEN 'Escalate immediately to emergency responders'
                WHEN 'high'     THEN 'Prioritise review within the next few hours'
                WHEN 'medium'   THEN 'Review within 24-48 hours'
                ELSE 'Add to the routine queue' END
            || '","Assign to the relevant responder","Gather additional details and evidence",'
            || '"Log for pattern and hotspot analysis"]')::json,
        'seed', 'seed-generator', i.created_at
    FROM incidents i
    LEFT JOIN analyses a ON a.incident_id = i.id
    WHERE a.id IS NULL;

    -- ---- sample conversations + messages ----
    INSERT INTO conversations (user_id, title, kind, created_at)
    SELECT s.id, 'Getting help', 'assistant',
           now() - ((random() * 20)::int || ' days')::interval
    FROM (SELECT id FROM users ORDER BY random() LIMIT 15) AS s;

    INSERT INTO chat_messages (conversation_id, role, content, created_at)
    SELECT c.id, 'user',
           'Hi, I''m not sure if what I''m experiencing counts as something to report.',
           c.created_at
    FROM conversations c WHERE c.title = 'Getting help'
    UNION ALL
    SELECT c.id, 'assistant',
           'Thank you for reaching out — you''ve taken a good first step. Could you share '
           || 'a little more about what happened, and whether anyone is in immediate danger?',
           c.created_at + INTERVAL '1 minute'
    FROM conversations c WHERE c.title = 'Getting help';

    RAISE NOTICE 'Seed complete: % users, 500 incidents + analyses, 15 conversations.', v_cnt;
END $$;
