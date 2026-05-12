-- SCHEMA PARA SUPABASE
-- Execute este script no SQL Editor do seu projeto Supabase

CREATE TYPE search_status AS ENUM ('pending', 'completed', 'failed', 'partial');

CREATE TABLE specialties (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    slug TEXT NOT NULL UNIQUE,
    label TEXT NOT NULL,
    search_terms TEXT[] DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE searches (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    client_instagram TEXT NOT NULL,
    specialty_id UUID REFERENCES specialties(id),
    status search_status DEFAULT 'pending',
    total_found INT DEFAULT 0,
    executed_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE reference_profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    search_id UUID REFERENCES searches(id) ON DELETE CASCADE,
    instagram_handle TEXT NOT NULL,
    instagram_url TEXT NOT NULL,
    full_name TEXT,
    bio TEXT,
    ad_library_url TEXT,
    active_ads_count INT DEFAULT 0,
    history_months INT DEFAULT 0,
    followers_count INT DEFAULT 0,
    avg_engagement_rate NUMERIC(5,2),
    score NUMERIC(5,2),
    rank_position INT,
    specialty_confirmed BOOLEAN DEFAULT FALSE,
    specialty_confidence NUMERIC(5,2),
    is_valid BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Índices para busca rápida
CREATE INDEX idx_profiles_search_id ON reference_profiles(search_id);
CREATE INDEX idx_profiles_score ON reference_profiles(score DESC);
