# Guia de Implementação e Configuração: MedAds Search

Este documento fornece as instruções passo a passo para configurar, instalar e rodar o **Buscador Inteligente de Referências Médicas**.

---

## 1. Como o Sistema Funciona

O sistema é dividido em três camadas principais:

1.  **Frontend (React + Vite):** Interface onde o analista insere o @ do cliente e a especialidade. Ele consome o backend e escuta o banco de dados Supabase via Realtime para atualizar os resultados conforme eles são encontrados.
2.  **Backend (FastAPI):** Orquestrador que recebe a requisição, verifica se há cache no banco e, caso contrário, dispara tarefas de scraping.
3.  **Engine de Scraping (Playwright) + IA (OpenAI):**
    -   **Playwright:** Navega na Biblioteca de Anúncios e no Instagram.
    -   **OpenAI:** Analisa as bios coletadas para garantir que o médico é da especialidade correta e gera insights. **Modelo atual: `gpt-4.1-mini`**

---

## 2. Versões Instaladas (Última Atualização: 2026-05-13)

### Ambiente de Execução
- **Node.js:** v22.17.1
- **npm:** 10.9.2
- **Python:** 3.13.3 (launcher `py` no Windows)

### Frontend (React + Vite)
- **vite:** 6.2.3
- **react:** 19.0.1
- **react-dom:** 19.0.1
- **tailwindcss:** 4.1.14
- **lucide-react:** 0.546.0
- **motion:** 12.23.24
- **recharts:** 3.8.1
- **react-markdown:** 10.1.0
- **@google/genai:** 1.29.0

### Backend (FastAPI + Python)
- **fastapi:** 0.136.1 (atualizado de 0.111.0)
- **uvicorn:** 0.46.0 (atualizado de 0.30.1)
- **playwright:** 1.59.0 (atualizado de 1.44.0)
- **pydantic:** 2.13.4 (atualizado de 2.7.4)
- **supabase:** 2.30.0 (atualizado de 2.5.1)
- **openai:** 2.36.0 (atualizado de 1.30.5)
- **python-dotenv:** 1.2.2 (atualizado de 1.0.1)
- **starlette:** 1.0.0
- **httpx:** 0.28.1
- **websockets:** 15.0.1

### Playwright Browsers
- **Chromium:** 147.0.7727.15 (playwright build v1217)
- **FFmpeg:** v1011
- **Chrome Headless Shell:** 147.0.7727.15

---

## 3. Dependências Necessárias

### Frontend
No diretório raiz (onde está o `package.json`):
```bash
npm install
```
*As principais bibliotecas instaladas são: `lucide-react`, `motion`, `recharts`, `supabase-js`, `react-markdown`.*

### Backend
No diretório `/backend`:
```bash
# Recomendado usar um ambiente virtual (venv)
python -m venv venv
source venv/bin/activate  # ou venv\Scripts\activate no Windows

# Instalar dependências do Python
pip install -r requirements.txt
```
*Dependências principais: `fastapi`, `playwright`, `supabase`, `openai`, `uvicorn`.*

> **Nota:** Versões específicas mais antigas no `requirements.txt` foram substituídas por versões mais recentes para compatibilidade com Python 3.13.3.

---

## 3. Configuração do Playwright (Crucial)

O Playwright não funciona apenas instalando o pacote via pip; você precisa baixar os binários dos navegadores:

```bash
# Após instalar o pip install playwright
playwright install chromium
```

### Dicas de Configuração para Scraping:
-   **Modo Headless:** Em produção, use `headless=True`. No desenvolvimento, use `False` para ver o navegador trabalhando.
-   **Stealth:** O código em `backend/scraper.py` já inicia o contexto com um `User-Agent` de navegador real para evitar bloqueios imediatos.

---

## 4. Configuração de API e Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto.

### Arquivo `.env` (Criado na instalação)
```env
# API Key da Gemini (para Google AI)
GEMINI_API_KEY="sua_chave_aqui"

# API Key da OpenAI (para Scoring e Validação)
OPEN_AI_KEY="sk-..."

# Configurações do Supabase
SUPABASE_URL="https://seu-projeto.supabase.co"
SUPABASE_KEY="sua-chave-aqui"

# URL do aplicativo
APP_URL="http://localhost:3000"
```

### Configurações do Frontend (`/.env`)
```env
# URL do seu projeto no Supabase
VITE_SUPABASE_URL="https://seu-projeto.supabase.co"
# Chave Anônima (pode ser pública) do seu projeto
VITE_SUPABASE_ANON_KEY="sua-chave-anon-aqui"
```

### Configurações do Backend (`/backend/.env`)
```env
# Chave da OpenAI para o Scoring e Validação
OPEN_AI_KEY="sk-..."

# Configurações do Supabase para o Python (Use a Service Role Key para escritas seguras)
SUPABASE_URL="https://seu-projeto.supabase.co"
SUPABASE_SERVICE_ROLE_KEY="sua-chave-service-role-aqui"

# Configuração do Redis (Caso use Celery para filas)
REDIS_URL="redis://localhost:6379/0"
```

---

## 5. Arquivos de Configuração Criados

Durante a instalação local, os seguintes arquivos foram criados:

### `backend/models.py`
Arquivo com os modelos Pydantic para as requisições da API:
```python
from pydantic import BaseModel

class SearchRequest(BaseModel):
    client_instagram: str
    specialty_id: str

class SearchResponse(BaseModel):
    search_id: str
    status: str
```

### `.env` (raiz do projeto)
Arquivo de variáveis de ambiente (veja seção 4 para detalhes).

---

## 6. Configuração do Banco de Dados (Supabase)

1.  Acesse o [Dashboard do Supabase](https://app.supabase.com/).
2.  Crie um novo projeto.
3.  Vá em **SQL Editor**.
4.  Copie e cole o conteúdo do arquivo `database_schema.sql` (que está na raíz deste projeto) e execute.
    -   Isso criará as tabelas de `searches`, `reference_profiles` e `specialties`.
    -   Também inserirá as 10 especialidades médicas principais.

---

## 7. Como Rodar o Ambiente de Desenvolvimento

### Passo 1: Iniciar o Backend
```bash
# Windows (usando py launcher)
cd backend
py main.py

# Ou com uvicorn diretamente:
cd backend
py -m uvicorn main:app --reload --port 8000
```

### Passo 2: Iniciar o Frontend
Em um novo terminal na raiz:
```bash
npm run dev
```

**Serviços disponíveis após iniciar:**
- Frontend: http://localhost:3000/
- Backend API: http://localhost:8000/
- API Docs (Swagger): http://localhost:8000/docs
- Health Check: http://localhost:8000/api/v1/health

### Passo 3: Iniciar o Worker de Scraping (Opcional, se usar Celery)
```bash
cd backend
celery -A tasks worker --loglevel=info
```

---

## 8. Estratégia Anti-Bloqueio (Dica de Arquiteto sênior)

Para escalar este sistema e evitar o bloqueio permanente do Meta/Instagram:
1.  **Proxies:** Utilize serviços como `BrightData` ou `Oxylabs`. Integre-os no lançamento do browser do Playwright:
    ```python
    browser = await p.chromium.launch(proxy={"server": "http://myproxy.com:3000"})
    ```
2.  **Cookies:** Salve cookies de sessões logadas (contas descartáveis) para acessar áreas que o Instagram bloqueia para visitantes anônimos.
3.  **Delays:** Nunca faça buscas sequenciais rápidas demais. Use `asyncio.sleep(random.uniform(2, 5))` entre as páginas.

---

## 9. Próximos Passos de Evolução
- [ ] Implementar integração com Google Sheets API para exportação automática.
- [ ] Adicionar OCR nos criativos dos anúncios para extrair texto de imagens.
- [ ] Criar sistema de login (Supabase Auth) para gerenciar múltiplos analistas da agência.
