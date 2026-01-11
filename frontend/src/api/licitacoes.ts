// frontend/src/api/licitacoes.ts
import api from "./axios";

export async function getMelhoresPropostas(token: string, limit: number = 20) {
  // Busca as melhores propostas baseadas em scoring (GET)
  const response = await api.get("/licitacoes/recomendadas", {
    params: { limit },
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
  return response.data;
}

export async function executarScraper(token: string) {
  // Executa o scraper e salva novas licitações (POST)
  const response = await api.post("/licitacoes", {}, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
  return response.data;
}
