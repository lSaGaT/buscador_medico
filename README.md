# Dossiê Técnico: Buscador Inteligente de Referências Médicas (MedAds Search)

Este documento detalha a arquitetura de nível corporativo projetada para resolver o problema de benchmarking manual de anúncios para médicos.

## 1. Justificativa da Stack
*   **FastAPI (Backend):** Escolhido pela alta performance (async/await) e tipagem rigorosa com Pydantic, essencial para processar grandes volumes de dados de scraping sem bloquear a thread principal.
*   **Playwright (Automação):** Superior ao Selenium por sua arquitetura baseada em eventos e facilidade de rodar em modo `stealth`, contornando sistemas básicos de anti-bot da Meta e Instagram.
*   **Supabase (Database/Realtime):** Elimina a necessidade de WebSockets complexos. O frontend "ouve" o status do scraping em tempo real através dos canais do Supabase.
*   **OpenAI (gpt-4o-mini):** Otimiza o custo/latência para a tarefa de classificação de texto (validação de especialidade) e geração de métricas qualitativas.

## 2. Estratégia de Scraping e Segurança
Para evitar bloqueios (Shadow Ban/IP Block):
1.  **Proxy Residencial:** Integração com pool de IPs residenciais (ex: Bright Data) para simular tráfego humano real.
2.  **User-Agent Rotation:** Cada worker do Celery utiliza um perfil de navegador e UA diferente baseado em dispositivos móveis reais.
3.  **Human Behavior Emulation:** O Playwright executa movimentos de mouse, scrolls e tempos de espera randômicos antes da coleta de dados.

## 3. Lógica de Scoring (Algoritmo Ponderado)
O Score (0-100) é calculado pela fórmula:
`Score = (AdsCount * 0.35) + (HistoryMonths * 0.30) + (EngagementRate * 0.20) + (AISpecialtyConfidence * 0.15)`

*   **Pode haver redução de pontos** se o engajamento for < 1% (suspeita de bots) ou se a Bio for excessivamente genérica.

## 4. Cache Inteligente e Snapshots
O sistema não apenas salva dados, mas cria **Snapshots Temporais**.
*   Ao encontrar uma busca anterior, o backend gera um `SearchDiff`.
*   O analista humano recebe um impacto visual (UI em Amber/Laranja) informando o que mudou (médicos novos, médicos que pararam de anunciar).
*   Isso permite que a agência entenda as **tendências sazonais** do mercado médico.

## 5. Escalabilidade e Monitoramento
*   **Horizontal:** Os workers do Celery podem ser escalados independentemente em clusters Kubernetes (K8s) ou AWS Lambda (para execuções rápidas).
*   **Custo:** O custo de IA é minimizado pelo uso de modelos `mini`. O maior custo operacional é o Proxy Residencial, que deve ser cobrado por GB/Consumo no modelo de negócio SaaS.

## 6. Sugestão de Deploy
1.  **Backend:** Google Cloud Run (Autoscaling) ou AWS ECS.
2.  **Database:** Supabase Cloud.
3.  **Frontend:** Vercel ou Netlify (Edge Functions para performance).
4.  **Workers:** Instâncias com GPU opcional ou alta memória para rodar múltiplos navegadores Playwright em paralelo.

---
*Este sistema foi projetado para ser robusto, auditável e altamente escalável para agências de marketing de grande porte.*
