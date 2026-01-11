import api from "./axios";

export interface LicitacaoAction {
  id: number;
  titulo: string;
  link: string;
  objeto: string;
  orgao: string | null;
  modalidade: string | null;
  valor_estimado: string | null;
  valor_estimado_numerico: number | null;
  cidade: string | null;
  estado: string | null;
  situacao: string | null;
  date_posted: string | null;
  action_created_at: string;
  notes: string | null;
}

export interface ActionsStatus {
  favorited: boolean;
  archived: boolean;
  ignored: boolean;
  notes: string | null;
}

export interface ActionsListResponse {
  licitacoes: LicitacaoAction[];
  total: number;
  limit: number;
  offset: number;
  has_more: boolean;
}

// Favoritar
export async function favoritarLicitacao(token: string, tenderId: number) {
  const res = await api.post(`/licitacoes/${tenderId}/favoritar`, {}, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return res.data;
}

export async function desfavoritarLicitacao(token: string, tenderId: number) {
  const res = await api.delete(`/licitacoes/${tenderId}/favoritar`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return res.data;
}

// Arquivar
export async function arquivarLicitacao(token: string, tenderId: number) {
  const res = await api.post(`/licitacoes/${tenderId}/arquivar`, {}, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return res.data;
}

export async function desarquivarLicitacao(token: string, tenderId: number) {
  const res = await api.delete(`/licitacoes/${tenderId}/arquivar`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return res.data;
}

// Ignorar
export async function ignorarLicitacao(token: string, tenderId: number) {
  const res = await api.post(`/licitacoes/${tenderId}/ignorar`, {}, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return res.data;
}

export async function designorarLicitacao(token: string, tenderId: number) {
  const res = await api.delete(`/licitacoes/${tenderId}/ignorar`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return res.data;
}

// Listar
export async function listarFavoritas(
  token: string,
  limit: number = 50,
  offset: number = 0
): Promise<ActionsListResponse> {
  const res = await api.get(`/licitacoes/favoritas?limit=${limit}&offset=${offset}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return res.data;
}

export async function listarArquivadas(
  token: string,
  limit: number = 50,
  offset: number = 0
): Promise<ActionsListResponse> {
  const res = await api.get(`/licitacoes/arquivadas?limit=${limit}&offset=${offset}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return res.data;
}

export async function listarIgnoradas(
  token: string,
  limit: number = 50,
  offset: number = 0
): Promise<ActionsListResponse> {
  const res = await api.get(`/licitacoes/ignoradas?limit=${limit}&offset=${offset}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return res.data;
}

// Obter status de ações
export async function obterAcoesLicitacao(
  token: string,
  tenderId: number
): Promise<ActionsStatus> {
  const res = await api.get(`/licitacoes/${tenderId}/acoes`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return res.data;
}

// Atualizar notas
export async function atualizarNotas(
  token: string,
  tenderId: number,
  notes: string
) {
  const res = await api.put(`/licitacoes/${tenderId}/notas?notes=${encodeURIComponent(notes)}`, {}, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return res.data;
}

