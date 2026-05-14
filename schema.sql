-- ============================================================
-- BUSCADOR DE REFERÊNCIAS DE TRÁFEGO PAGO
-- Schema Supabase
-- ============================================================

-- ============================================================
-- ENUMS
-- ============================================================

CREATE TYPE search_status AS ENUM (
    'pending',      -- busca iniciada, ainda processando
    'completed',    -- busca concluída com sucesso
    'failed',       -- busca falhou (erro de API, bloqueio, etc)
    'partial'       -- busca concluída mas com menos de 10 resultados
);

CREATE TYPE cache_decision AS ENUM (
    'use_cache',        -- humano decidiu usar dados existentes
    'force_new_search', -- humano decidiu refazer a busca
    'pending_review'    -- aguardando análise humana
);

CREATE TYPE diff_level AS ENUM (
    'none',     -- nenhuma diferença
    'low',      -- diferença pequena (< 10% dos perfis mudaram)
    'medium',   -- diferença média (10–30% mudaram)
    'high'      -- diferença grande (> 30% mudaram)
);

-- ============================================================
-- TABELA: specialties
-- Cadastro de especialidades médicas suportadas
-- ============================================================

CREATE TABLE specialties (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    slug            TEXT NOT NULL UNIQUE,           -- ex: 'dermatologia'
    label           TEXT NOT NULL,                  -- ex: 'Dermatologia'
    search_terms    TEXT[] NOT NULL DEFAULT '{}',   -- termos usados na busca: ['dermatologista','pele','acne']
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ============================================================
-- TABELA: searches
-- Cada execução da ferramenta — um registro por busca
-- ============================================================

CREATE TABLE searches (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    client_instagram    TEXT NOT NULL,              -- @ do cliente (input)
    specialty_id        UUID NOT NULL REFERENCES specialties(id),
    status              search_status NOT NULL DEFAULT 'pending',
    total_found         INT NOT NULL DEFAULT 0,     -- quantos perfis válidos retornou
    search_terms_used   TEXT[] NOT NULL DEFAULT '{}', -- termos que foram usados nessa execução
    error_message       TEXT,                       -- se status = failed, detalha o erro
    justification       TEXT,                       -- se total_found < 10, explica o motivo
    executed_at         TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    duration_ms         INT,                        -- tempo de execução em ms
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ============================================================
-- TABELA: reference_profiles
-- Cada médico encontrado em uma busca
-- ============================================================

CREATE TABLE reference_profiles (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    search_id               UUID NOT NULL REFERENCES searches(id) ON DELETE CASCADE,

    -- Identificação
    instagram_handle        TEXT NOT NULL,          -- @handle
    instagram_url           TEXT NOT NULL,          -- url completa do perfil
    full_name               TEXT,                   -- nome completo extraído do perfil
    bio                     TEXT,                   -- bio completa do Instagram

    -- Ad Library
    ad_library_url          TEXT NOT NULL,          -- link direto para os anúncios na biblioteca
    active_ads_count        INT NOT NULL DEFAULT 0, -- quantidade de anúncios ativos agora
    oldest_ad_date          DATE,                   -- data do anúncio mais antigo encontrado
    history_months          INT,                    -- tempo em meses desde o primeiro anúncio

    -- Métricas Instagram
    followers_count         INT,
    posts_count             INT,
    avg_engagement_rate     NUMERIC(5,2),           -- % médio dos últimos 12 posts
    avg_likes               INT,
    avg_comments            INT,
    recent_posts_analyzed   INT,                    -- quantos posts foram analisados

    -- Validação de especialidade
    specialty_confirmed     BOOLEAN NOT NULL DEFAULT FALSE,
    specialty_confidence    NUMERIC(5,2),           -- 0 a 100, retorno da OpenAI
    specialty_raw_response  TEXT,                   -- resposta bruta da OpenAI para auditoria

    -- Score
    score                           NUMERIC(5,2),   -- 0 a 100
    score_ads_active                NUMERIC(5,2),   -- parcela do score: anúncios ativos
    score_history                   NUMERIC(5,2),   -- parcela do score: histórico
    score_engagement                NUMERIC(5,2),   -- parcela do score: engajamento
    score_specialty_focus           NUMERIC(5,2),   -- parcela do score: foco na especialidade

    -- Controle
    is_valid                BOOLEAN NOT NULL DEFAULT TRUE, -- FALSE se não passou nos critérios eliminatórios
    discard_reason          TEXT,                          -- motivo do descarte se is_valid = false
    rank_position           INT,                           -- posição no ranking final (1 a 10)

    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ============================================================
-- TABELA: search_snapshots
-- Agrega os dados de uma busca de forma resumida
-- para facilitar comparação entre execuções
-- ============================================================

CREATE TABLE search_snapshots (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    search_id               UUID NOT NULL REFERENCES searches(id) ON DELETE CASCADE,
    specialty_id            UUID NOT NULL REFERENCES specialties(id),

    -- Resumo do resultado
    total_profiles          INT NOT NULL DEFAULT 0,
    avg_score               NUMERIC(5,2),
    avg_active_ads          NUMERIC(5,2),
    avg_followers           NUMERIC(10,2),
    avg_engagement          NUMERIC(5,2),
    top_handle              TEXT,           -- @ do perfil com maior score nessa busca
    top_score               NUMERIC(5,2),

    -- Lista resumida de handles encontrados (para diff rápido)
    handles_found           TEXT[] NOT NULL DEFAULT '{}',

    snapshot_at             TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ============================================================
-- TABELA: search_diffs
-- Comparação calculada entre duas buscas da mesma especialidade
-- Gerada automaticamente a cada nova busca
-- ============================================================

CREATE TABLE search_diffs (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    specialty_id            UUID NOT NULL REFERENCES specialties(id),

    -- Buscas comparadas
    search_old_id           UUID NOT NULL REFERENCES searches(id),
    search_new_id           UUID NOT NULL REFERENCES searches(id),
    days_between            INT NOT NULL,           -- dias entre as duas buscas

    -- Perfis que mudaram
    handles_added           TEXT[] NOT NULL DEFAULT '{}',   -- apareceram na nova busca
    handles_removed         TEXT[] NOT NULL DEFAULT '{}',   -- sumiram na nova busca
    handles_maintained      TEXT[] NOT NULL DEFAULT '{}',   -- presentes nas duas

    -- Variações calculadas
    profiles_changed_pct    NUMERIC(5,2),   -- % de perfis que mudaram
    avg_score_delta         NUMERIC(5,2),   -- diferença no score médio
    avg_ads_delta           NUMERIC(5,2),   -- diferença na média de anúncios ativos
    diff_level              diff_level NOT NULL DEFAULT 'none',

    -- Decisão humana
    cache_decision          cache_decision NOT NULL DEFAULT 'pending_review',
    decision_note           TEXT,           -- observação livre do analista
    decided_at              TIMESTAMPTZ,    -- quando o humano tomou a decisão
    decided_by              TEXT,           -- identificador do analista (email ou nome)

    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ============================================================
-- TABELA: search_ttl_config
-- TTL configurável por especialidade (ou global)
-- ============================================================

CREATE TABLE search_ttl_config (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    specialty_id        UUID REFERENCES specialties(id), -- NULL = configuração global
    ttl_days            INT NOT NULL DEFAULT 15,         -- dias até considerar busca "antiga"
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT unique_specialty_ttl UNIQUE (specialty_id)
);

-- TTL global padrão (specialty_id = NULL)
INSERT INTO search_ttl_config (specialty_id, ttl_days)
VALUES (NULL, 15);

-- ============================================================
-- VIEWS
-- ============================================================

-- Última busca por especialidade
CREATE VIEW v_latest_search_per_specialty AS
SELECT DISTINCT ON (s.specialty_id)
    s.id AS search_id,
    s.specialty_id,
    sp.slug AS specialty_slug,
    sp.label AS specialty_label,
    s.status,
    s.total_found,
    s.executed_at,
    -- TTL configurado (especialidade ou global)
    COALESCE(
        (SELECT ttl_days FROM search_ttl_config WHERE specialty_id = s.specialty_id),
        (SELECT ttl_days FROM search_ttl_config WHERE specialty_id IS NULL)
    ) AS ttl_days,
    -- Dias desde a última busca
    EXTRACT(DAY FROM NOW() - s.executed_at)::INT AS days_since_search,
    -- Está dentro do TTL?
    EXTRACT(DAY FROM NOW() - s.executed_at) <= COALESCE(
        (SELECT ttl_days FROM search_ttl_config WHERE specialty_id = s.specialty_id),
        (SELECT ttl_days FROM search_ttl_config WHERE specialty_id IS NULL)
    ) AS within_ttl
FROM searches s
JOIN specialties sp ON sp.id = s.specialty_id
WHERE s.status IN ('completed', 'partial')
ORDER BY s.specialty_id, s.executed_at DESC;

-- Top perfis por especialidade (última busca válida)
CREATE VIEW v_top_profiles_per_specialty AS
SELECT
    sp.slug AS specialty_slug,
    sp.label AS specialty_label,
    s.executed_at AS search_date,
    rp.rank_position,
    rp.instagram_handle,
    rp.instagram_url,
    rp.ad_library_url,
    rp.active_ads_count,
    rp.history_months,
    rp.followers_count,
    rp.avg_engagement_rate,
    rp.score,
    rp.specialty_confirmed,
    rp.specialty_confidence
FROM reference_profiles rp
JOIN searches s ON s.id = rp.search_id
JOIN specialties sp ON sp.id = s.specialty_id
JOIN v_latest_search_per_specialty ls ON ls.search_id = s.id
WHERE rp.is_valid = TRUE
ORDER BY sp.slug, rp.rank_position;

-- Histórico de diffs por especialidade
CREATE VIEW v_diff_history_per_specialty AS
SELECT
    sp.slug AS specialty_slug,
    sp.label AS specialty_label,
    sd.days_between,
    sd.profiles_changed_pct,
    sd.avg_score_delta,
    sd.avg_ads_delta,
    sd.diff_level,
    sd.handles_added,
    sd.handles_removed,
    sd.cache_decision,
    sd.decision_note,
    sd.decided_at,
    sd.created_at AS diff_generated_at
FROM search_diffs sd
JOIN specialties sp ON sp.id = sd.specialty_id
ORDER BY sp.slug, sd.created_at DESC;

-- ============================================================
-- FUNÇÃO: calcular diff_level automaticamente
-- ============================================================

CREATE OR REPLACE FUNCTION calculate_diff_level(changed_pct NUMERIC)
RETURNS diff_level AS $$
BEGIN
    IF changed_pct IS NULL OR changed_pct = 0 THEN
        RETURN 'none';
    ELSIF changed_pct < 10 THEN
        RETURN 'low';
    ELSIF changed_pct <= 30 THEN
        RETURN 'medium';
    ELSE
        RETURN 'high';
    END IF;
END;
$$ LANGUAGE plpgsql IMMUTABLE;

-- ============================================================
-- FUNÇÃO: gerar diff entre duas buscas
-- Chamada pelo Python após cada nova busca completa
-- ============================================================

CREATE OR REPLACE FUNCTION generate_search_diff(
    p_search_old_id UUID,
    p_search_new_id UUID
)
RETURNS UUID AS $$
DECLARE
    v_diff_id           UUID;
    v_specialty_id      UUID;
    v_handles_old       TEXT[];
    v_handles_new       TEXT[];
    v_handles_added     TEXT[];
    v_handles_removed   TEXT[];
    v_handles_maintained TEXT[];
    v_changed_pct       NUMERIC;
    v_score_delta       NUMERIC;
    v_ads_delta         NUMERIC;
    v_days_between      INT;
    v_old_exec          TIMESTAMPTZ;
    v_new_exec          TIMESTAMPTZ;
BEGIN
    -- Pega specialty e datas
    SELECT specialty_id, executed_at INTO v_specialty_id, v_old_exec
    FROM searches WHERE id = p_search_old_id;

    SELECT executed_at INTO v_new_exec
    FROM searches WHERE id = p_search_new_id;

    v_days_between := EXTRACT(DAY FROM v_new_exec - v_old_exec)::INT;

    -- Handles das duas buscas
    SELECT ARRAY_AGG(instagram_handle) INTO v_handles_old
    FROM reference_profiles
    WHERE search_id = p_search_old_id AND is_valid = TRUE;

    SELECT ARRAY_AGG(instagram_handle) INTO v_handles_new
    FROM reference_profiles
    WHERE search_id = p_search_new_id AND is_valid = TRUE;

    -- Calcula added / removed / maintained
    SELECT ARRAY_AGG(h) INTO v_handles_added
    FROM UNNEST(v_handles_new) h
    WHERE h != ALL(COALESCE(v_handles_old, '{}'));

    SELECT ARRAY_AGG(h) INTO v_handles_removed
    FROM UNNEST(v_handles_old) h
    WHERE h != ALL(COALESCE(v_handles_new, '{}'));

    SELECT ARRAY_AGG(h) INTO v_handles_maintained
    FROM UNNEST(v_handles_old) h
    WHERE h = ANY(COALESCE(v_handles_new, '{}'));

    -- % de perfis que mudaram
    v_changed_pct := (
        (COALESCE(ARRAY_LENGTH(v_handles_added, 1), 0) +
         COALESCE(ARRAY_LENGTH(v_handles_removed, 1), 0))::NUMERIC
        /
        NULLIF(COALESCE(ARRAY_LENGTH(v_handles_old, 1), 0), 0)
    ) * 100;

    -- Delta de score médio
    SELECT
        (SELECT AVG(score) FROM reference_profiles WHERE search_id = p_search_new_id AND is_valid = TRUE) -
        (SELECT AVG(score) FROM reference_profiles WHERE search_id = p_search_old_id AND is_valid = TRUE)
    INTO v_score_delta;

    -- Delta de anúncios ativos médios
    SELECT
        (SELECT AVG(active_ads_count) FROM reference_profiles WHERE search_id = p_search_new_id AND is_valid = TRUE) -
        (SELECT AVG(active_ads_count) FROM reference_profiles WHERE search_id = p_search_old_id AND is_valid = TRUE)
    INTO v_ads_delta;

    -- Insere o diff
    INSERT INTO search_diffs (
        specialty_id,
        search_old_id,
        search_new_id,
        days_between,
        handles_added,
        handles_removed,
        handles_maintained,
        profiles_changed_pct,
        avg_score_delta,
        avg_ads_delta,
        diff_level
    ) VALUES (
        v_specialty_id,
        p_search_old_id,
        p_search_new_id,
        v_days_between,
        COALESCE(v_handles_added, '{}'),
        COALESCE(v_handles_removed, '{}'),
        COALESCE(v_handles_maintained, '{}'),
        COALESCE(v_changed_pct, 0),
        v_score_delta,
        v_ads_delta,
        calculate_diff_level(v_changed_pct)
    )
    RETURNING id INTO v_diff_id;

    RETURN v_diff_id;
END;
$$ LANGUAGE plpgsql;

-- ============================================================
-- FUNÇÃO: updated_at automático
-- ============================================================

CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_specialties_updated_at
    BEFORE UPDATE ON specialties
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

CREATE TRIGGER trg_ttl_config_updated_at
    BEFORE UPDATE ON search_ttl_config
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

-- ============================================================
-- ÍNDICES
-- ============================================================

CREATE INDEX idx_searches_specialty_id     ON searches(specialty_id);
CREATE INDEX idx_searches_executed_at      ON searches(executed_at DESC);
CREATE INDEX idx_searches_status           ON searches(status);
CREATE INDEX idx_searches_client           ON searches(client_instagram);

CREATE INDEX idx_reference_profiles_search_id       ON reference_profiles(search_id);
CREATE INDEX idx_reference_profiles_handle          ON reference_profiles(instagram_handle);
CREATE INDEX idx_reference_profiles_score           ON reference_profiles(score DESC);
CREATE INDEX idx_reference_profiles_valid           ON reference_profiles(is_valid);

CREATE INDEX idx_snapshots_specialty_id    ON search_snapshots(specialty_id);
CREATE INDEX idx_snapshots_search_id       ON search_snapshots(search_id);

CREATE INDEX idx_diffs_specialty_id        ON search_diffs(specialty_id);
CREATE INDEX idx_diffs_search_new          ON search_diffs(search_new_id);
CREATE INDEX idx_diffs_cache_decision      ON search_diffs(cache_decision);

-- ============================================================
-- SEED: especialidades iniciais
-- ============================================================

INSERT INTO specialties (slug, label, search_terms) VALUES
('dermatologia',    'Dermatologia',     ARRAY['dermatologista','dermatologia','pele','acne','botox','harmonização']),
('nutrologia',      'Nutrologia',       ARRAY['nutrólogo','nutrologia','emagrecimento','medicina do peso','ozempic']),
('ortopedia',       'Ortopedia',        ARRAY['ortopedista','ortopedia','coluna','joelho','quadril','esportes']),
('cardiologia',     'Cardiologia',      ARRAY['cardiologista','cardiologia','coração','pressão','arritmia']),
('ginecologia',     'Ginecologia',      ARRAY['ginecologista','ginecologia','saúde da mulher','hormônio','menopausa']),
('oftalmologia',    'Oftalmologia',     ARRAY['oftalmologista','oftalmologia','visão','óculos','cirurgia ocular','catarata']),
('psiquiatria',     'Psiquiatria',      ARRAY['psiquiatra','psiquiatria','saúde mental','ansiedade','depressão']),
('endocrinologia',  'Endocrinologia',   ARRAY['endocrinologista','endocrinologia','tireoide','diabetes','hormônios']),
('urologia',        'Urologia',         ARRAY['urologista','urologia','próstata','disfunção erétil','rim']),
('neurologia',      'Neurologia',       ARRAY['neurologista','neurologia','enxaqueca','epilepsia','Alzheimer']);
