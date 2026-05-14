/**
 * Representa uma especialidade médica no sistema.
 */
export interface Specialty {
  id: string;
  slug: string;
  label: string;
  search_terms: string[];
}

/**
 * Status possíveis de uma busca.
 */
export type SearchStatus = 'pending' | 'completed' | 'failed' | 'partial';

/**
 * Registro de uma busca efetuada.
 */
export interface Search {
  id: string;
  client_instagram: string;
  specialty_id: string;
  status: SearchStatus;
  total_found: number;
  executed_at: string;
  justification?: string;
  error_message?: string;
}

/**
 * Perfil de referência retornado pela busca.
 */
export interface ReferenceProfile {
  id: string;
  search_id: string;
  instagram_handle: string;
  instagram_url: string;
  full_name: string;
  bio: string;
  ad_library_url: string;
  active_ads_count: number;
  history_months: number;
  followers_count: number;
  avg_engagement_rate: number;
  score: number;
  rank_position: number;
  specialty_confirmed: boolean;
  specialty_confidence: number;
  is_valid: boolean;
}

/**
 * Diferença calculada entre buscas para cache.
 */
export interface SearchDiff {
  id: string;
  search_old_id: string;
  search_new_id: string;
  days_between: number;
  handles_added: string[];
  handles_removed: string[];
  handles_maintained: string[];
  profiles_changed_pct: number;
  avg_score_delta: number;
  avg_ads_delta: number;
  diff_level: 'none' | 'low' | 'medium' | 'high';
  cache_decision: 'use_cache' | 'force_new_search' | 'pending_review';
}
