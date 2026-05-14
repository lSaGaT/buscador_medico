import { supabase } from '../lib/supabase';
import { Specialty } from '../types';

export const supabaseService = {
  /**
   * Busca todas as especialidades do banco de dados
   */
  async getSpecialties(): Promise<Specialty[]> {
    try {
      console.log('🔍 Buscando especialidades do Supabase...');

      const { data, error, status } = await supabase
        .from('specialties')
        .select('*')
        .order('label', { ascending: true });

      console.log('📊 Resposta Supabase:', { status, data, error });

      if (error) {
        console.error('❌ Erro Supabase:', error);
        throw error;
      }

      if (!data || data.length === 0) {
        console.warn('⚠️ Nenhuma especialidade encontrada no banco');
        return [];
      }

      console.log(`✅ ${data.length} especialidades carregadas`);

      return data.map(item => ({
        id: item.id,
        slug: item.slug,
        label: item.label,
        search_terms: item.search_terms || []
      }));
    } catch (error) {
      console.error('❌ Erro ao buscar especialidades:', error);
      return [];
    }
  },

  /**
   * Cria uma nova especialidade no banco de dados
   */
  async createSpecialty(label: string, searchTerms: string[]): Promise<Specialty | null> {
    try {
      console.log('➕ Criando especialidade:', { label, searchTerms });

      // Gera slug a partir do label
      const slug = label
        .toLowerCase()
        .normalize('NFD')
        .replace(/[̀-ͯ]/g, '')
        .replace(/\s+/g, '-')
        .replace(/[^a-z0-9-]/g, '');

      const { data, error, status } = await supabase
        .from('specialties')
        .insert({
          slug,
          label,
          search_terms: searchTerms
        })
        .select()
        .single();

      console.log('📊 Resposta Supabase:', { status, data, error });

      if (error) {
        console.error('❌ Erro ao criar:', error);
        throw error;
      }

      console.log('✅ Especialidade criada com sucesso!');

      return {
        id: data.id,
        slug: data.slug,
        label: data.label,
        search_terms: data.search_terms || []
      };
    } catch (error) {
      console.error('❌ Erro ao criar especialidade:', error);
      throw error;
    }
  },

  /**
   * Deleta uma especialidade
   */
  async deleteSpecialty(id: string): Promise<boolean> {
    try {
      const { error } = await supabase
        .from('specialties')
        .delete()
        .eq('id', id);

      if (error) throw error;
      return true;
    } catch (error) {
      console.error('Erro ao deletar especialidade:', error);
      return false;
    }
  },

  /**
   * Salva uma busca no banco de dados
   */
  async saveSearch(clientInstagram: string, specialtyId: string, results: any[]): Promise<string | null> {
    try {
      // Cria o registro de busca
      const { data: searchData, error: searchError } = await supabase
        .from('searches')
        .insert({
          client_instagram: clientInstagram,
          specialty_id: specialtyId,
          status: 'completed',
          total_found: results.length,
          executed_at: new Date().toISOString()
        })
        .select()
        .single();

      if (searchError) throw searchError;

      // Salva os perfis encontrados
      if (results.length > 0) {
        const profiles = results.map((profile, idx) => ({
          search_id: searchData.id,
          instagram_handle: profile.instagram_handle,
          instagram_url: `https://instagram.com/${profile.instagram_handle}`,
          full_name: profile.full_name,
          bio: profile.bio,
          ad_library_url: profile.ad_library_url,
          active_ads_count: profile.active_ads_count,
          history_months: profile.history_months,
          followers_count: profile.followers_count,
          avg_engagement_rate: profile.avg_engagement_rate,
          specialty_confirmed: profile.specialty_confirmed,
          score: profile.score,
          rank_position: idx + 1,
          is_valid: true
        }));

        const { error: profilesError } = await supabase
          .from('reference_profiles')
          .insert(profiles);

        if (profilesError) throw profilesError;
      }

      return searchData.id;
    } catch (error) {
      console.error('Erro ao salvar busca:', error);
      return null;
    }
  },

  /**
   * Busca histórico de buscas
   */
  async getSearchHistory(): Promise<any[]> {
    try {
      const { data, error } = await supabase
        .from('searches')
        .select(`
          *,
          specialty:specialties(label)
        `)
        .order('executed_at', { ascending: false })
        .limit(50);

      if (error) throw error;

      return data || [];
    } catch (error) {
      console.error('Erro ao buscar histórico:', error);
      return [];
    }
  }
};
