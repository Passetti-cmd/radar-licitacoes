import api from "./axios";

export interface FiltrosLicitacoes {
  palavra_chave?: string;
  orgao?: string;
  categoria?: string;
  estado?: string;
  cidade?: string;
  valor_minimo?: number;
  valor_maximo?: number;
  modalidade?: string;
  situacao?: string;
  tipo_empresa?: string;
  ordenar_por?: "score" | "valor" | "data";
  ordem?: "asc" | "desc";
  pagina?: number;
  por_pagina?: number;
}

export interface LicitacaoFiltrada {
  id: number;
  titulo: string;
  link: string;
  objeto: string;
  orgao: string | null;
  modalidade: string | null;
  numero_processo: string | null;
  valor_estimado: string | null;
  valor_estimado_numerico: number | null;
  cidade: string | null;
  estado: string | null;
  situacao: string | null;
  id_pncp: string | null;
  date_posted: string | null;
  ultima_atualizacao: string | null;
  origin: string | null;
  matches_count: number;
}

export interface ResultadoFiltros {
  licitacoes: LicitacaoFiltrada[];
  total: number;
  pagina: number;
  por_pagina: number;
  total_paginas: number;
}

export async function buscarLicitacoesFiltradas(
  token: string,
  filtros: FiltrosLicitacoes
): Promise<ResultadoFiltros> {
  const params = new URLSearchParams();
  
  Object.entries(filtros).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") {
      params.append(key, String(value));
    }
  });

  const res = await api.get(`/licitacoes/filtradas?${params.toString()}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return res.data;
}

