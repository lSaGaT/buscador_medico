import { ReferenceProfile, Search } from '../types';

/**
 * Service para comunicação entre o Frontend e o Backend FastAPI/Supabase
 */
export const apiService = {
  /**
   * Inicia uma nova busca via Backend
   */
  async startSearch(clientHandle: string, specialtyId: string): Promise<string> {
    // No ambiente real, faria um POST para o seu FastAPI
    // O FastAPI enviaria o Job para o Celery e retornaria o ID da busca
    const response = await fetch('/api/v1/search', {
      method: 'POST',
      body: JSON.stringify({ client_instagram: clientHandle, specialty_id: specialtyId })
    });
    const data = await response.json();
    return data.search_id;
  },

  /**
   * Escuta as mudanças no perfil via Supabase Realtime
   */
  subscribeToCurrentSearch(searchId: string, callback: (profiles: ReferenceProfile[]) => void) {
    // Exemplo de como funcionaria com o cliente Supabase importado
    /*
    supabase
      .from(`reference_profiles:search_id=eq.${searchId}`)
      .on('INSERT', (payload) => {
         // Re-fetch ou gerencia estado local
      })
      .subscribe();
    */
  }
};
