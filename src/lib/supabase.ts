import { createClient } from '@supabase/supabase-js';

// URL direta do Supabase (garante que usa a correta)
const SUPABASE_URL = 'https://znwdnfwfkfjsnbrrdqjv.supabase.co';
const SUPABASE_ANON_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inpud2RuZndma2Zqc25icnJkcWp2Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3Nzg2OTYwNjMsImV4cCI6MjA5NDI3MjA2M30.BJk1uB4DQGO83v6Siq3e-Y9WgUCuF-l3hhLigj0OGFo';

console.log('🔌 Supabase URL sendo usada:', SUPABASE_URL);

export const supabase = createClient(SUPABASE_URL, SUPABASE_ANON_KEY);
