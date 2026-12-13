-- Migration 002: Development Need Index saved indicator weight presets
CREATE TABLE IF NOT EXISTS development_indicator_configs (
    id SERIAL PRIMARY KEY,
    profile_name VARCHAR(80) NOT NULL UNIQUE,
    weights_json TEXT NOT NULL,
    min_indicators INTEGER NOT NULL DEFAULT 4,
    created_by VARCHAR(80) NOT NULL DEFAULT 'system',
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
