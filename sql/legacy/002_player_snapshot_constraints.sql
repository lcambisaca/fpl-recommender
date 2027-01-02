-- Only for the early local schema missing both selected_by_percent and the primary key.
-- Skip on current installations. Existing rows must satisfy the constraints.
ALTER TABLE public.player_snapshots
    ADD COLUMN selected_by_percent NUMERIC CHECK (selected_by_percent BETWEEN 0 AND 100),
    ALTER COLUMN now_cost SET NOT NULL,
    ALTER COLUMN minutes SET NOT NULL,
    ALTER COLUMN goals_scored SET NOT NULL,
    ALTER COLUMN assists SET NOT NULL,
    ADD PRIMARY KEY (player_id, observed_at);
