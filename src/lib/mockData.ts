import { Specialty, ReferenceProfile, Search, SearchDiff } from '../types';

export const MOCK_SPECIALTIES: Specialty[] = [
  { id: '1', slug: 'dermatologia', label: 'Dermatologia', search_terms: ['dermatologista', 'botox', 'pele'] },
  { id: '2', slug: 'nutrologia', label: 'Nutrologia', search_terms: ['nutrólogo', 'emagrecimento', 'ozempic'] },
  { id: '3', slug: 'ortopedia', label: 'Ortopedia', search_terms: ['ortopedista', 'coluna'] },
];

export const MOCK_SEARCH: Search = {
  id: 'search_001',
  client_instagram: '@clinica_exemplo',
  specialty_id: '1',
  status: 'completed',
  total_found: 8,
  executed_at: new Date().toISOString(),
};

export const MOCK_PROFILES: ReferenceProfile[] = [
  {
    id: 'p1',
    search_id: 'search_001',
    instagram_handle: '@dra_larissa_dermato',
    instagram_url: 'https://instagram.com/dra_larissa_dermato',
    full_name: 'Dra. Larissa Mendes',
    bio: 'Especialista em Rejuvenescimento Facial | CRM 12345 | Botox e Preenchimento',
    ad_library_url: 'https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=BR&view_all_page_id=123',
    active_ads_count: 14,
    history_months: 8,
    followers_count: 45000,
    avg_engagement_rate: 2.8,
    score: 92,
    rank_position: 1,
    specialty_confirmed: true,
    specialty_confidence: 98,
    is_valid: true
  },
  {
    id: 'p2',
    search_id: 'search_001',
    instagram_handle: '@clinicadermato_br',
    instagram_url: 'https://instagram.com/clinicadermato_br',
    full_name: 'Clínica Dermato Brasil',
    bio: 'Referência em tratamentos dermatológicos avançados. Equipe multidisciplinar.',
    ad_library_url: 'https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=BR&view_all_page_id=456',
    active_ads_count: 8,
    history_months: 12,
    followers_count: 12500,
    avg_engagement_rate: 1.5,
    score: 84,
    rank_position: 2,
    specialty_confirmed: true,
    specialty_confidence: 95,
    is_valid: true
  },
  {
    id: 'p3',
    search_id: 'search_001',
    instagram_handle: '@dr_rodolfo_pele',
    instagram_url: 'https://instagram.com/dr_rodolfo_pele',
    full_name: 'Dr. Rodolfo Silva',
    bio: 'Médico Dermatologista | Focado em Acne e Doenças da Pele.',
    ad_library_url: 'https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=BR&view_all_page_id=789',
    active_ads_count: 3,
    history_months: 2,
    followers_count: 8900,
    avg_engagement_rate: 3.2,
    score: 68,
    rank_position: 3,
    specialty_confirmed: true,
    specialty_confidence: 99,
    is_valid: true
  }
];

export const MOCK_DIFF: SearchDiff = {
  id: 'diff_001',
  search_old_id: 'search_old_999',
  search_new_id: 'search_001',
  days_between: 15,
  handles_added: ['@dra_larissa_dermato'],
  handles_removed: ['@antigo_perfil_exemplo'],
  handles_maintained: ['@clinicadermato_br'],
  profiles_changed_pct: 33.3,
  avg_score_delta: 4.5,
  avg_ads_delta: 2.1,
  diff_level: 'medium',
  cache_decision: 'pending_review'
};

export const MOCK_SEARCH_HISTORY: Search[] = [
  {
    id: 'h1',
    client_instagram: '@dr_john_skincare',
    specialty_id: '1',
    status: 'completed',
    total_found: 10,
    executed_at: '2026-05-01T10:00:00Z',
  },
  {
    id: 'h2',
    client_instagram: '@nutri_vida',
    specialty_id: '2',
    status: 'completed',
    total_found: 12,
    executed_at: '2026-04-28T14:30:00Z',
  },
  {
    id: 'h3',
    client_instagram: '@orto_center',
    specialty_id: '3',
    status: 'partial',
    total_found: 4,
    executed_at: '2026-04-25T09:15:00Z',
    justification: 'Especialidade muito nichada em cirurgia de mão.'
  }
];

export const MOCK_GLOBAL_INSIGHTS = {
  average_ads_by_specialty: [
    { name: 'Dermatologia', value: 12 },
    { name: 'Nutrologia', value: 8 },
    { name: 'Ortopedia', value: 5 },
    { name: 'Cardiologia', value: 6 },
    { name: 'Ginecologia', value: 9 },
  ],
  market_growth: [
    { month: 'Jan', ads: 450 },
    { month: 'Fev', ads: 520 },
    { month: 'Mar', ads: 610 },
    { month: 'Abr', ads: 750 },
    { month: 'Mai', ads: 890 },
  ]
};
