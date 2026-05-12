import React, { useState, useEffect } from 'react';
import { 
  Search as SearchIcon, 
  Target, 
  Users, 
  Activity, 
  BarChart3, 
  TrendingUp, 
  Instagram, 
  LayoutDashboard, 
  History, 
  Settings,
  ArrowRight,
  ExternalLink,
  ChevronRight,
  ShieldCheck,
  AlertCircle
} from 'lucide-react';
import { motion, AnimatePresence } from 'motion/react';
import { 
  MOCK_SPECIALTIES, 
  MOCK_PROFILES, 
  MOCK_SEARCH, 
  MOCK_DIFF,
  MOCK_SEARCH_HISTORY,
  MOCK_GLOBAL_INSIGHTS 
} from './lib/mockData';
import { Specialty, ReferenceProfile, Search, SearchDiff } from './types';
import { 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip as RechartsTooltip, 
  ResponsiveContainer,
  Cell,
  LineChart,
  Line,
  AreaChart,
  Area
} from 'recharts';

/**
 * Buscador Inteligente de Referências Médicas
 * Design System: Modern Tech / Clean Swiss
 */

export default function App() {
  const [activeTab, setActiveTab] = useState<'search' | 'history' | 'insights' | 'settings'>('search');
  const [clientHandle, setClientHandle] = useState('');
  const [specialtyId, setSpecialtyId] = useState('');
  const [isSearching, setIsSearching] = useState(false);
  const [showResults, setShowResults] = useState(false);
  const [results, setResults] = useState<ReferenceProfile[]>([]);
  const [diff, setDiff] = useState<SearchDiff | null>(null);

  const [specialties, setSpecialties] = useState<Specialty[]>(MOCK_SPECIALTIES);
  const [newSpecialtyLabel, setNewSpecialtyLabel] = useState('');
  const [newSpecialtyTerms, setNewSpecialtyTerms] = useState('');

  const handleAddSpecialty = (e: React.FormEvent) => {
    e.preventDefault();
    if (!newSpecialtyLabel) return;
    
    const newSpecialty: Specialty = {
      id: Math.random().toString(36).substr(2, 9),
      slug: newSpecialtyLabel.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/\s+/g, '-'),
      label: newSpecialtyLabel,
      search_terms: newSpecialtyTerms.split(',').map(t => t.trim()).filter(t => t !== ''),
    };

    setSpecialties([...specialties, newSpecialty]);
    setNewSpecialtyLabel('');
    setNewSpecialtyTerms('');
  };

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (!clientHandle || !specialtyId) return;

    setIsSearching(true);
    // Simulação do fluxo assíncrono (Job Queue)
    setTimeout(() => {
      setIsSearching(false);
      setShowResults(true);
      setResults(MOCK_PROFILES);
      setDiff(MOCK_DIFF);
    }, 2500);
  };

  return (
    <div className="flex h-screen bg-[#F9FAFB] text-[#111827] font-sans selection:bg-blue-100">
      {/* Sidebar Navigation */}
      <aside className="w-64 border-r border-gray-200 bg-white flex flex-col">
        <div className="p-6">
          <div className="flex items-center gap-2 mb-8 pointer-events-none">
            <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
              <Target className="text-white w-5 h-5" />
            </div>
            <h1 className="font-bold text-lg tracking-tight">MedAds Search</h1>
          </div>

          <nav className="space-y-1">
            <NavItem 
              active={activeTab === 'search'} 
              onClick={() => { setActiveTab('search'); setShowResults(false); }} 
              icon={<LayoutDashboard size={18} />} 
              label="Buscador" 
            />
            <NavItem 
              active={activeTab === 'history'} 
              onClick={() => setActiveTab('history')} 
              icon={<History size={18} />} 
              label="Histórico & Cache" 
            />
            <NavItem 
              active={activeTab === 'insights'} 
              onClick={() => setActiveTab('insights')} 
              icon={<BarChart3 size={18} />} 
              label="Insights Globais" 
            />
          </nav>
        </div>

        <div className="mt-auto p-6 border-t border-gray-100">
          <NavItem 
            active={activeTab === 'settings'} 
            onClick={() => setActiveTab('settings')} 
            icon={<Settings size={18} />} 
            label="Configurações" 
          />
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="flex-1 overflow-y-auto">
        <header className="h-16 border-b border-gray-200 bg-white/80 backdrop-blur-md sticky top-0 z-10 flex items-center justify-between px-8">
          <div className="text-sm text-gray-500 font-medium capitalize">
            {activeTab} <ChevronRight size={14} className="inline mx-1" /> 
            <span className="text-gray-900">
              {activeTab === 'search' ? (showResults ? 'Resultado' : 'Novo Benchmarking') : 'Painel Administrativo'}
            </span>
          </div>
          
          <div className="flex items-center gap-4">
            <div className="px-3 py-1 bg-green-50 text-green-700 text-xs font-bold rounded-full border border-green-100">
              System Active
            </div>
            <div className="w-8 h-8 rounded-full bg-gray-100 border border-gray-200" />
          </div>
        </header>

        <div className="max-w-6xl mx-auto p-8">
          <AnimatePresence mode="wait">
            {activeTab === 'search' && !showResults && (
              <motion.div 
                key="search-form"
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                className="max-w-2xl px-4"
              >
                {/* Search Implementation ... [keeping same logic] */}
                <div className="mb-8">
                  <h2 className="text-3xl font-bold tracking-tight mb-2">Iniciar Nova Referência</h2>
                  <p className="text-gray-500">Automatize a busca de perfis médicos de alta performance para benchmarking de anúncios.</p>
                </div>

                <form onSubmit={handleSearch} className="bg-white p-8 rounded-2xl border border-gray-200 shadow-sm space-y-6">
                  <div className="space-y-2">
                    <label className="text-sm font-semibold text-gray-700">Instagram do Cliente</label>
                    <div className="relative">
                      <span className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400 font-medium">@</span>
                      <input 
                        type="text" 
                        value={clientHandle}
                        onChange={(e) => setClientHandle(e.target.value)}
                        placeholder="clinica_exemplo"
                        className="w-full pl-8 pr-4 py-3 rounded-xl border border-gray-200 focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 transition-all outline-none"
                      />
                    </div>
                  </div>

                  <div className="space-y-2">
                    <label className="text-sm font-semibold text-gray-700">Especialidade Médica</label>
                    <select 
                      value={specialtyId}
                      onChange={(e) => setSpecialtyId(e.target.value)}
                      className="w-full px-4 py-3 rounded-xl border border-gray-200 focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 transition-all outline-none bg-white appearance-none"
                    >
                      <option value="">Selecione uma especialidade...</option>
                      {specialties.map(s => (
                        <option key={s.id} value={s.id}>{s.label}</option>
                      ))}
                    </select>
                  </div>

                  <button 
                    type="submit"
                    disabled={isSearching}
                    className={`w-full py-4 rounded-xl font-bold text-white transition-all flex items-center justify-center gap-2 ${
                      isSearching ? 'bg-gray-400 cursor-not-allowed' : 'bg-blue-600 hover:bg-blue-700 active:scale-[0.98]'
                    }`}
                  >
                    {isSearching ? (
                      <>
                        <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                        Executando Automação...
                      </>
                    ) : (
                      <>
                        <SearchIcon size={20} />
                        Buscar Referências
                      </>
                    )}
                  </button>
                </form>

                <div className="mt-8 grid grid-cols-3 gap-6">
                  <SearchFeatureCard icon={<Target className="text-blue-500" />} label="Meta Ad Library" desc="Mapeamento de criativos ativos" />
                  <SearchFeatureCard icon={<Instagram className="text-pink-500" />} label="Instagram Search" desc="Métricas de perfil em tempo real" />
                  <SearchFeatureCard icon={<ShieldCheck className="text-green-500" />} label="AI Verification" desc="Validação de especialidade por IA" />
                </div>
              </motion.div>
            )}

            {showResults && (
              <motion.div 
                key="results"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="space-y-8 pb-12"
              >
                {/* Header dos Resultados */}
                <div className="flex items-end justify-between">
                  <div>
                    <button 
                      onClick={() => setShowResults(false)}
                      className="text-sm font-semibold text-blue-600 hover:text-blue-700 mb-2 flex items-center gap-1"
                    >
                      <ArrowRight size={14} className="rotate-180" /> Voltar para busca
                    </button>
                    <h2 className="text-3xl font-bold tracking-tight">Top Referências Encontradas</h2>
                    <p className="text-gray-500">Benchmark para @{clientHandle} em {MOCK_SPECIALTIES.find(s => s.id === specialtyId)?.label}</p>
                  </div>
                  
                  <div className="flex gap-3">
                    <button className="px-5 py-2.5 bg-white border border-gray-200 rounded-xl font-semibold hover:bg-gray-50 transition-colors">Exportar Planilha</button>
                    <button className="px-5 py-2.5 bg-blue-600 text-white rounded-xl font-semibold hover:bg-blue-700 transition-colors">Gerar Relatório PDF</button>
                  </div>
                </div>

                {/* Banner de Cache / Diff */}
                {diff && (
                  <motion.div 
                    initial={{ scale: 0.98, opacity: 0 }}
                    animate={{ scale: 1, opacity: 1 }}
                    className="p-6 bg-amber-50 rounded-2xl border border-amber-200 flex items-start justify-between gap-6"
                  >
                    <div className="flex gap-4">
                      <div className="p-3 bg-amber-100 rounded-xl text-amber-700">
                        <History size={24} />
                      </div>
                      <div>
                        <h3 className="font-bold text-amber-900">Análise de Cache Disponível</h3>
                        <p className="text-sm text-amber-800/80 mt-1 max-w-xl">
                          Identificamos uma busca anterior (15 dias atrás) para esta especialidade. 
                          <span className="font-bold"> {diff.handles_added.length} novos </span> médicos apareceram e o score médio do nicho 
                          <span className="font-bold"> {diff.avg_score_delta > 0 ? 'subiu' : 'caiu'} {Math.abs(diff.avg_score_delta)}%</span>.
                        </p>
                      </div>
                    </div>
                    <div className="flex gap-2 shrink-0">
                      <button className="px-4 py-2 bg-white border border-amber-300 text-amber-800 rounded-lg text-sm font-bold hover:bg-amber-100 transition-colors">Ver Comparativo</button>
                      <button className="px-4 py-2 bg-amber-600 text-white rounded-lg text-sm font-bold hover:bg-amber-700 transition-colors">Adotar Cache</button>
                    </div>
                  </motion.div>
                )}

                {/* Dashboard de Métricas da Busca */}
                <div className="grid grid-cols-4 gap-6">
                  <MetricCard label="Média de Anúncios Ativos" value="9.4" sub="No nicho" icon={<Activity className="text-blue-500" />} />
                  <MetricCard label="Crescimento Engagement" value="+12%" sub="Últimos 30d" icon={<TrendingUp className="text-green-500" />} />
                  <MetricCard label="Perfis Analisados" value="48" sub="Triagem IA" icon={<Users className="text-purple-500" />} />
                  <MetricCard label="Score Médio Grupo" value="81.3" sub="Qualificação" icon={<ShieldCheck className="text-indigo-500" />} />
                </div>

                {/* Gráfico de Ranking */}
                <div className="bg-white p-6 rounded-2xl border border-gray-200">
                  <h3 className="font-bold mb-6 flex items-center gap-2">
                    <BarChart3 size={18} className="text-blue-600" />
                    Comparativo de Score por Referência
                  </h3>
                  <div className="h-64">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={results}>
                        <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E5E7EB" />
                        <XAxis dataKey="instagram_handle" axisLine={false} tickLine={false} tick={{ fontSize: 12, fill: '#6B7280' }} />
                        <YAxis hide />
                        <RechartsTooltip 
                          cursor={{ fill: '#F3F4F6' }}
                          content={({ active, payload }) => {
                            if (active && payload && payload.length) {
                              return (
                                <div className="bg-white p-3 border border-gray-200 shadow-xl rounded-lg">
                                  <p className="font-bold text-sm">{payload[0].payload.instagram_handle}</p>
                                  <p className="text-blue-600 font-bold text-lg">{payload[0].value}%</p>
                                </div>
                              );
                            }
                            return null;
                          }}
                        />
                        <Bar dataKey="score" radius={[8, 8, 0, 0]} barSize={40}>
                          {results.map((entry, index) => (
                            <Cell key={`cell-${index}`} fill={index === 0 ? '#2563EB' : '#93C5FD'} />
                          ))}
                        </Bar>
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </div>

                {/* Lista de Cards de Perfis */}
                <div className="space-y-4">
                  <h3 className="font-bold text-xl">Ranking de Qualidade</h3>
                  <div className="grid grid-cols-1 gap-4">
                    {results.map((profile, idx) => (
                      <ProfileCard key={profile.id} profile={profile} rank={idx + 1} />
                    ))}
                  </div>
                </div>
                
                {results.length < 10 && (
                  <div className="p-6 bg-blue-50/50 border border-dashed border-blue-200 rounded-2xl flex items-center gap-4 text-blue-700">
                    <AlertCircle size={20} />
                    <p className="text-sm font-medium">
                      <span className="font-bold">Nota do Sistema:</span> Exibindo apenas {results.length} resultados pois a especialidade é de alta competitividade e poucos médicos possuem maturidade de escala em anúncios ativos agora.
                    </p>
                  </div>
                )}
              </motion.div>
            )}

            {activeTab === 'history' && (
              <motion.div 
                key="history"
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                className="space-y-8"
              >
                <div>
                  <h2 className="text-3xl font-bold tracking-tight mb-2">Histórico de Buscas</h2>
                  <p className="text-gray-500">Gerencie snapshots anteriores e utilize dados em cache para economia de tokens.</p>
                </div>

                <div className="bg-white rounded-2xl border border-gray-200 overflow-hidden">
                  <table className="w-full text-left border-collapse">
                    <thead>
                      <tr className="bg-gray-50 text-xs font-bold text-gray-500 uppercase tracking-wider border-b border-gray-200">
                        <th className="px-6 py-4">Data Execução</th>
                        <th className="px-6 py-4">Cliente</th>
                        <th className="px-6 py-4">Especialidade</th>
                        <th className="px-6 py-4">Resultados</th>
                        <th className="px-6 py-4">Status</th>
                        <th className="px-6 py-4 text-right">Ações</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-100">
                      {MOCK_SEARCH_HISTORY.map((item) => (
                        <tr key={item.id} className="hover:bg-gray-50 transition-colors">
                          <td className="px-6 py-4 text-sm text-gray-600">
                            {new Date(item.executed_at).toLocaleDateString()}
                          </td>
                          <td className="px-6 py-4 text-sm font-bold">{item.client_instagram}</td>
                          <td className="px-6 py-4 text-sm">
                            {MOCK_SPECIALTIES.find(s => s.id === item.specialty_id)?.label}
                          </td>
                          <td className="px-6 py-4 text-sm font-medium text-blue-600">{item.total_found} perfis</td>
                          <td className="px-6 py-4">
                            <span className={`px-2 py-1 text-[10px] font-bold rounded-full border ${
                              item.status === 'completed' 
                                ? 'bg-green-50 text-green-700 border-green-100' 
                                : 'bg-amber-50 text-amber-700 border-amber-100'
                            }`}>
                              {item.status.toUpperCase()}
                            </span>
                          </td>
                          <td className="px-6 py-4 text-right">
                            <button className="text-blue-600 hover:text-blue-800 font-bold text-xs">Acessar Snapshot</button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </motion.div>
            )}

            {activeTab === 'insights' && (
              <motion.div 
                key="insights"
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                className="space-y-8"
              >
                <div>
                  <h2 className="text-3xl font-bold tracking-tight mb-2">Insights de Mercado</h2>
                  <p className="text-gray-500">Dados agregados de centenas de buscas médicas mapeadas no sistema.</p>
                </div>

                <div className="grid grid-cols-2 gap-8">
                  <div className="bg-white p-8 rounded-2xl border border-gray-200">
                    <h3 className="font-bold mb-8 flex items-center gap-2">
                      <TrendingUp size={18} className="text-blue-600" /> volume de Anúncios por Mês (Global)
                    </h3>
                    <div className="h-64">
                      <ResponsiveContainer width="100%" height="100%">
                        <AreaChart data={MOCK_GLOBAL_INSIGHTS.market_growth}>
                          <defs>
                            <linearGradient id="colorAds" x1="0" y1="0" x2="0" y2="1">
                              <stop offset="5%" stopColor="#2563EB" stopOpacity={0.1}/>
                              <stop offset="95%" stopColor="#2563EB" stopOpacity={0}/>
                            </linearGradient>
                          </defs>
                          <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#F3F4F6" />
                          <XAxis dataKey="month" axisLine={false} tickLine={false} tick={{ fontSize: 12 }} />
                          <YAxis hide />
                          <RechartsTooltip />
                          <Area type="monotone" dataKey="ads" stroke="#2563EB" fillOpacity={1} fill="url(#colorAds)" strokeWidth={3} />
                        </AreaChart>
                      </ResponsiveContainer>
                    </div>
                  </div>

                  <div className="bg-white p-8 rounded-2xl border border-gray-200">
                    <h3 className="font-bold mb-8 flex items-center gap-2">
                      <Target size={18} className="text-blue-600" /> Ticket Médio de Ads p/ Especialidade
                    </h3>
                    <div className="h-64">
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={MOCK_GLOBAL_INSIGHTS.average_ads_by_specialty}>
                          <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#F3F4F6" />
                          <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{ fontSize: 10 }} />
                          <YAxis axisLine={false} tickLine={false} />
                          <RechartsTooltip />
                          <Bar dataKey="value" fill="#93C5FD" radius={[4, 4, 0, 0]} />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  </div>
                </div>

                <div className="p-8 bg-indigo-600 rounded-2xl text-white flex items-center justify-between">
                  <div>
                    <h3 className="text-2xl font-bold mb-2">Trend Alert: Dermatologia em Alta</h3>
                    <p className="text-indigo-100 max-w-lg">
                      O nicho de dermatologia cresceu 24% em volume de anúncios ativos este mês. Recomendamos atualizar o benchmark para clientes atuais.
                    </p>
                  </div>
                  <button className="px-6 py-3 bg-white text-indigo-600 rounded-xl font-bold hover:bg-indigo-50 transition-colors">
                    Fazer Varredura Agora
                  </button>
                </div>
              </motion.div>
            )}

            {activeTab === 'settings' && (
              <motion.div 
                key="settings"
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                className="space-y-8"
              >
                <div>
                  <h2 className="text-3xl font-bold tracking-tight mb-2">Configurações do Sistema</h2>
                  <p className="text-gray-500">Ajuste chaves de API, limites de scraping e regras de automação.</p>
                </div>

                <div className="grid grid-cols-3 gap-8">
                  <div className="col-span-2 space-y-6">
                    <div className="bg-white p-8 rounded-2xl border border-gray-200 space-y-6">
                      <div className="flex items-center justify-between">
                        <h3 className="font-bold flex items-center gap-2"><Target size={18} /> Gerenciar Especialidades</h3>
                      </div>
                      
                      <form onSubmit={handleAddSpecialty} className="p-4 bg-gray-50 rounded-xl border border-gray-100 space-y-4">
                        <p className="text-xs font-bold text-gray-500 uppercase">Cadastrar Nova Especialidade</p>
                        <div className="grid grid-cols-2 gap-4">
                          <div className="space-y-1">
                            <label className="text-xs font-semibold text-gray-600">Nome da Especialidade</label>
                            <input 
                              type="text" 
                              value={newSpecialtyLabel}
                              onChange={(e) => setNewSpecialtyLabel(e.target.value)}
                              placeholder="ex: Endocrinologia"
                              className="w-full px-3 py-2 text-sm rounded-lg border border-gray-200 bg-white" 
                            />
                          </div>
                          <div className="space-y-1">
                            <label className="text-xs font-semibold text-gray-600">Termos de Busca (separados por vírgula)</label>
                            <input 
                              type="text" 
                              value={newSpecialtyTerms}
                              onChange={(e) => setNewSpecialtyTerms(e.target.value)}
                              placeholder="ex: tireoide, diabetes, dr"
                              className="w-full px-3 py-2 text-sm rounded-lg border border-gray-200 bg-white" 
                            />
                          </div>
                        </div>
                        <button 
                          type="submit"
                          className="w-full py-2 bg-blue-600 text-white text-sm font-bold rounded-lg hover:bg-blue-700 transition-colors"
                        >
                          Adicionar à Base de Dados
                        </button>
                      </form>

                      <div className="space-y-2">
                        <p className="text-xs font-bold text-gray-500 uppercase">Especialidades Ativas</p>
                        <div className="grid grid-cols-2 gap-2">
                          {specialties.map(s => (
                            <div key={s.id} className="flex items-center justify-between p-3 bg-white border border-gray-100 rounded-lg text-sm">
                              <span className="font-medium text-gray-700">{s.label}</span>
                              <span className="text-[10px] text-gray-400 font-mono">{s.search_terms.length} termos</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    </div>

                    <div className="bg-white p-8 rounded-2xl border border-gray-200 space-y-6">
                      <h3 className="font-bold flex items-center gap-2"><ShieldCheck size={18} /> API Credentials</h3>
                      <div className="space-y-4">
                        <div className="space-y-2">
                          <label className="text-sm font-semibold text-gray-600">OpenAI API Key (gpt-4o-mini)</label>
                          <input type="password" value="************************" readOnly className="w-full px-4 py-3 rounded-xl border border-gray-200 bg-gray-50 focus:outline-none" />
                        </div>
                        <div className="space-y-2">
                          <label className="text-sm font-semibold text-gray-600">Supabase Service Role Key</label>
                          <input type="password" value="************************" readOnly className="w-full px-4 py-3 rounded-xl border border-gray-200 bg-gray-50 focus:outline-none" />
                        </div>
                      </div>
                    </div>

                    <div className="bg-white p-8 rounded-2xl border border-gray-200 space-y-6">
                      <h3 className="font-bold flex items-center gap-2"><ArrowRight size={18} /> Scraping Rules</h3>
                      <div className="grid grid-cols-2 gap-6">
                        <div className="space-y-2">
                          <label className="text-sm font-semibold text-gray-600">Default Cache TTL (Days)</label>
                          <select defaultValue="15 Dias" className="w-full px-4 py-3 rounded-xl border border-gray-200 bg-white">
                            <option>7 Dias</option>
                            <option>15 Dias</option>
                            <option>30 Dias</option>
                          </select>
                        </div>
                        <div className="space-y-2">
                          <label className="text-sm font-semibold text-gray-600">Max Results p/ Search</label>
                          <input type="number" defaultValue={10} className="w-full px-4 py-3 rounded-xl border border-gray-200 bg-white" />
                        </div>
                      </div>
                    </div>
                  </div>

                  <div className="space-y-6">
                    <div className="bg-white p-6 rounded-2xl border border-gray-200">
                      <h3 className="font-bold mb-4">Proxy Status</h3>
                      <div className="flex items-center gap-3 mb-6">
                        <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse" />
                        <span className="text-sm font-bold text-green-700">Residential Proxy: Online</span>
                      </div>
                      <div className="space-y-3">
                        <div className="flex justify-between text-xs font-bold text-gray-400">
                          <span>BANDWIDTH USAGE</span>
                          <span>42%</span>
                        </div>
                        <div className="w-full h-2 bg-gray-100 rounded-full overflow-hidden">
                          <div className="w-[42%] h-full bg-blue-600" />
                        </div>
                      </div>
                    </div>

                    <div className="bg-blue-50 p-6 rounded-2xl border border-blue-100 border-dashed">
                      <p className="text-xs text-blue-700 leading-relaxed italic">
                        "Lembre-se de rotacionar suas contas de scraping quinzenalmente para manter a taxa de sucesso acima de 95%."
                      </p>
                    </div>
                  </div>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </main>
    </div>
  );
}

function NavItem({ active, onClick, icon, label }: { active: boolean, onClick: () => void, icon: React.ReactNode, label: string }) {
  return (
    <button 
      onClick={onClick}
      className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-semibold transition-all ${
        active 
          ? 'bg-blue-50 text-blue-700' 
          : 'text-gray-500 hover:bg-gray-100 hover:text-gray-900'
      }`}
    >
      {icon}
      {label}
    </button>
  );
}

function MetricCard({ label, value, sub, icon }: { label: string, value: string, sub: string, icon: React.ReactNode }) {
  return (
    <div className="bg-white p-6 rounded-2xl border border-gray-200">
      <div className="flex items-center justify-between mb-4">
        <div className="p-2 bg-gray-50 rounded-lg">{icon}</div>
        <span className="text-xs font-bold text-gray-400 tracking-wider">REALTIME</span>
      </div>
      <div className="text-2xl font-bold">{value}</div>
      <div className="text-sm font-medium text-gray-500 mt-1">{label}</div>
      <div className="text-[10px] text-gray-400 mt-2 font-bold uppercase">{sub}</div>
    </div>
  );
}

function SearchFeatureCard({ icon, label, desc }: { icon: React.ReactNode, label: string, desc: string }) {
  return (
    <div className="bg-white p-5 rounded-2xl border border-gray-200 hover:border-blue-200 hover:shadow-lg hover:shadow-blue-500/5 transition-all group">
      <div className="p-2.5 bg-gray-50 rounded-xl w-fit mb-4 group-hover:bg-white transition-colors">{icon}</div>
      <h3 className="font-bold text-sm mb-1">{label}</h3>
      <p className="text-xs text-gray-500 leading-relaxed">{desc}</p>
    </div>
  );
}

function ProfileCard({ profile, rank }: { profile: ReferenceProfile, rank: number }) {
  return (
    <motion.div 
      initial={{ opacity: 0, x: -10 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay: rank * 0.1 }}
      className="bg-white p-6 rounded-2xl border border-gray-200 hover:shadow-xl hover:shadow-gray-200/50 transition-all group flex items-start gap-6"
    >
      <div className="w-12 h-12 rounded-full bg-blue-50 border border-blue-100 flex items-center justify-center shrink-0">
        <span className="text-blue-700 font-bold text-xl">{rank}</span>
      </div>
      
      <div className="flex-1 min-w-0">
        <div className="flex items-center justify-between gap-4 mb-2">
          <div className="flex items-center gap-2">
            <h4 className="font-bold text-lg truncate">{profile.full_name}</h4>
            <span className="text-xs font-medium text-gray-400">{profile.instagram_handle}</span>
            {profile.specialty_confirmed && (
              <div className="flex items-center gap-1 px-2 py-0.5 bg-blue-50 text-blue-600 rounded-full text-[10px] font-bold border border-blue-100">
                <ShieldCheck size={10} /> IA VALIDADO
              </div>
            )}
          </div>
          <div className="flex items-center gap-4 text-xs font-bold text-gray-400">
            <span className="flex items-center gap-1"><Users size={14} /> {(profile.followers_count / 1000).toFixed(1)}k</span>
            <span className="flex items-center gap-1"><Activity size={14} /> {profile.avg_engagement_rate}% egr</span>
          </div>
        </div>
        
        <p className="text-sm text-gray-600 line-clamp-2 mb-4 pr-12">{profile.bio}</p>
        
        <div className="flex items-center gap-6">
          <div className="flex-1 bg-gray-50 p-3 rounded-xl border border-gray-100 flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-white rounded-lg border border-gray-200 flex flex-col items-center justify-center">
                <span className="text-blue-600 font-bold text-sm leading-tight">{profile.active_ads_count}</span>
                <span className="text-[8px] text-gray-400 font-bold uppercase leading-tight">ADS</span>
              </div>
              <div>
                <div className="text-xs font-bold">Anúncios Ativos</div>
                <div className="text-[10px] text-gray-500">Histórico de {profile.history_months} meses</div>
              </div>
            </div>
            <a 
              href={profile.ad_library_url} 
              target="_blank" 
              rel="noreferrer"
              className="text-xs font-bold text-blue-600 flex items-center gap-1 hover:underline"
            >
              Ver na Biblioteca <ExternalLink size={12} />
            </a>
          </div>

          <div className="w-48 text-right">
            <div className="text-[10px] font-bold text-gray-400 mb-1 uppercase tracking-wider">Quality Score</div>
            <div className="flex items-center justify-end gap-3">
              <div className="flex-1 h-2 bg-gray-100 rounded-full overflow-hidden">
                <motion.div 
                  initial={{ width: 0 }}
                  animate={{ width: `${profile.score}%` }}
                  className={`h-full rounded-full ${profile.score > 85 ? 'bg-blue-600' : 'bg-blue-400'}`}
                />
              </div>
              <span className="text-xl font-black text-gray-900 leading-none">{profile.score}</span>
            </div>
          </div>
        </div>
      </div>
    </motion.div>
  );
}
