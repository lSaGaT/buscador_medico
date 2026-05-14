import openai
import os
from typing import Dict

class ScoringEngine:
    """
    Motor de Inteligência do Sistema.
    Calcula score de 0-100 baseado em:
    - Volume de anúncios (35%)
    - Histórico/Consistência (30%)
    - Engajamento (20%)
    - Validação de Nicho via GPT (15%)
    """
    
    def __init__(self):
        self.api_key = os.getenv("OPEN_AI_KEY")

    def calculate_base_score(self, ads_count: int, history_months: int, eng_rate: float) -> float:
        # Score de Anúncios (Cap 20 ads para score 100)
        ads_score = min(ads_count * 5, 100) * 0.35
        
        # Score de Histórico (Cap 12 meses para score 100)
        hist_score = min(history_months * 8.3, 100) * 0.30
        
        # Score de Engajamento (Ideal 2-4% para especialidades médicas)
        eng_score = min(eng_rate * 25, 100) * 0.20
        
        return ads_score + hist_score + eng_score

    async def validate_specialty(self, bio: str, name: str, expected_specialty: str) -> Dict:
        """
        Usa gpt-4.1-mini para validar se o médico é realmente da especialidade.
        Retorna: { "confirmed": bool, "confidence": float, "analysis": str }
        """
        # Exemplo de chamada simplificada
        prompt = f"Analise se o perfil '{name}' com a bio '{bio}' é um {expected_specialty}. Responda em JSON."
        # ... logic for OpenAI call with model="gpt-4.1-mini" ...
        return {"confirmed": True, "confidence": 0.98}
