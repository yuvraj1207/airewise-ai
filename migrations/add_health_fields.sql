-- Migration: Add expanded health profile columns to `user` table.
ALTER TABLE user
    ADD COLUMN age_group VARCHAR(20) NOT NULL DEFAULT '',
    ADD COLUMN is_smoker BOOLEAN NOT NULL DEFAULT FALSE,
    ADD COLUMN has_copd BOOLEAN NOT NULL DEFAULT FALSE,
    ADD COLUMN has_heart_condition BOOLEAN NOT NULL DEFAULT FALSE,
    ADD COLUMN has_diabetes BOOLEAN NOT NULL DEFAULT FALSE,
    ADD COLUMN is_pregnant BOOLEAN NOT NULL DEFAULT FALSE,
    ADD COLUMN occupation_outdoor BOOLEAN NOT NULL DEFAULT FALSE,
    ADD COLUMN commute_duration_mins INT NULL,
    ADD COLUMN home_city VARCHAR(100) NOT NULL DEFAULT '',
    ADD COLUMN home_lat DOUBLE NULL,
    ADD COLUMN home_lon DOUBLE NULL,
    ADD COLUMN health_notes TEXT NOT NULL;
