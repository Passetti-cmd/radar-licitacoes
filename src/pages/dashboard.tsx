// frontend/src/pages/Dashboard.tsx

import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getMelhoresPropostas, executarScraper } from "../api/licitacoes";
import { getMatches } from "../api/matches";
import Navbar from "../components/navbar";
import { 
  FiSearch, 
  FiFileText, 
  FiTarget, 
  FiRefreshCw, 
  FiExternalLink,
  FiCalendar,
  FiMapPin,
  FiTag,
  FiTrendingUp,
  FiAlertCircle,
  FiStar,
  FiAward
} from "react-icons/fi";

export default function Dashboard() {
  const [melhoresPropostas, setMelhoresPropostas] = useState<any[]>([]);
  const [matches, setMatches] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [totalPropostas, setTotalPropostas] = useState(0);
  const [totalMatches, setTotalMatches] = useState(0);
  const navigate = useNavigate();

  const fetchData = async (showRefreshing = false) => {
    try {
      const token = localStorage.getItem("token") || "";
      if (!token) {
        alert("Você precisa estar logado para acessar o dashboard!");
        return navigate("/");
      }

      if (showRefreshing) setRefreshing(true);

      const [propostasData, matchesData] = await Promise.all([
        getMelhoresPropostas(token, 20), // Limite de 20 melhores propostas
        getMatches(token, 50, 0), // Limite de 50 matches, offset 0
      ]);

      // Ajusta para nova estrutura de resposta
      const propostas = propostasData?.propostas || propostasData || [];
      const matchesList = matchesData?.matches || matchesData || [];
      
      setMelhoresPropostas(propostas);
      setMatches(matchesList);
      setTotalPropostas(propostasData?.total || propostas.length);
      setTotalMatches(matchesData?.total || matchesList.length);
    } catch (error: any) {
      console.error("Erro ao buscar dados:", error);
      if (error?.response?.status === 401) {
        alert("Sessão expirada ou inválida. Faça login novamente.");
        localStorage.removeItem("token");
        navigate("/");
      }
    } finally {
      setRefreshing(false);
    }
  };

  useEffect(() => {
    fetchData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleRunScraper = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem("token") || "";
      if (!token) {
        alert("Você precisa estar logado!");
        return navigate("/");
      }
      
      await executarScraper(token);
      
      // Aguarda um pouco e busca os dados atualizados
      setTimeout(() => {
        fetchData();
      }, 2000);
    } catch (err: any) {
      console.error("Erro ao executar o robô", err);
      alert(err?.response?.data?.detail || "Erro ao executar o robô");
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <Navbar />
      <div className="min-h-screen bg-gradient-secondary">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {/* Header com estatísticas */}
          <div className="mb-8">
            <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 mb-6">
              <div>
                <h1 className="text-4xl font-bold text-gray-900 mb-2">Dashboard</h1>
                <p className="text-gray-600">Acompanhe suas oportunidades de licitações</p>
              </div>
              <div className="flex gap-3">
                <button
                  onClick={() => fetchData(true)}
                  disabled={refreshing}
                  className="flex items-center space-x-2 px-4 py-2 bg-white text-gray-700 rounded-lg shadow-soft hover:shadow-strong transition-all disabled:opacity-50"
                >
                  <FiRefreshCw className={`${refreshing ? 'animate-spin' : ''}`} />
                  <span>Atualizar</span>
                </button>
                <button
                  onClick={handleRunScraper}
                  disabled={loading}
                  className="flex items-center space-x-2 px-6 py-2 bg-gradient-to-r from-indigo-600 to-purple-600 text-white rounded-lg shadow-soft hover:shadow-strong transition-all disabled:opacity-50 font-semibold"
                >
                  <FiSearch className={loading ? 'animate-spin' : ''} />
                  <span>{loading ? "Buscando..." : "Buscar Licitações"}</span>
                </button>
              </div>
            </div>

            {/* Cards de estatísticas */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
              <div className="bg-white rounded-xl p-6 shadow-soft card-hover">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600 mb-1">Melhores Propostas</p>
                    <p className="text-3xl font-bold text-gray-900">{melhoresPropostas.length}</p>
                    {totalPropostas > melhoresPropostas.length && (
                      <p className="text-xs text-gray-500 mt-1">
                        Mostrando {melhoresPropostas.length} de {totalPropostas}
                      </p>
                    )}
                  </div>
                  <div className="bg-gradient-to-br from-yellow-100 to-orange-100 p-3 rounded-lg">
                    <FiStar className="text-yellow-600 text-2xl" />
                  </div>
                </div>
              </div>

              <div className="bg-white rounded-xl p-6 shadow-soft card-hover">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600 mb-1">Correspondências</p>
                    <p className="text-3xl font-bold text-gray-900">{matches.length}</p>
                    {totalMatches > matches.length && (
                      <p className="text-xs text-gray-500 mt-1">
                        Mostrando {matches.length} de {totalMatches}
                      </p>
                    )}
                  </div>
                  <div className="bg-green-100 p-3 rounded-lg">
                    <FiTarget className="text-green-600 text-2xl" />
                  </div>
                </div>
              </div>

              <div className="bg-white rounded-xl p-6 shadow-soft card-hover">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600 mb-1">Score Médio</p>
                    <p className="text-3xl font-bold text-gray-900">
                      {melhoresPropostas.length > 0 
                        ? `${Math.round(melhoresPropostas.reduce((acc, p) => acc + (p.score || 0), 0) / melhoresPropostas.length)}`
                        : "0"
                      }
                    </p>
                  </div>
                  <div className="bg-purple-100 p-3 rounded-lg">
                    <FiAward className="text-purple-600 text-2xl" />
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Seção de Melhores Propostas */}
          <div className="mb-8">
            <div className="flex items-center justify-between mb-6">
              <div className="flex items-center space-x-3">
                <div className="bg-gradient-to-br from-yellow-100 to-orange-100 p-2 rounded-lg">
                  <FiStar className="text-yellow-600 text-xl" />
                </div>
                <div>
                  <h2 className="text-2xl font-bold text-gray-900">Melhores Propostas</h2>
                  <p className="text-sm text-gray-600">Licitações mais relevantes para o seu perfil (ordenadas por score)</p>
                </div>
              </div>
            </div>

            {melhoresPropostas.length === 0 ? (
              <div className="bg-white rounded-xl p-12 text-center shadow-soft">
                <FiStar className="text-gray-400 text-5xl mx-auto mb-4" />
                <p className="text-gray-600 text-lg mb-2">Nenhuma proposta recomendada</p>
                <p className="text-gray-500 text-sm">Execute a busca para encontrar as melhores propostas para você</p>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {melhoresPropostas.map((item, index) => (
                  <div
                    key={item.id || index}
                    className="bg-white rounded-xl p-6 shadow-soft card-hover border-l-4 border-yellow-500 relative"
                  >
                    {/* Badge de score */}
                    <div className="absolute top-4 right-4">
                      <div className="bg-gradient-to-br from-yellow-400 to-orange-500 text-white px-3 py-1 rounded-full text-xs font-bold flex items-center space-x-1">
                        <FiStar className="text-xs" />
                        <span>{item.score?.toFixed(0) || 0}</span>
                      </div>
                    </div>

                    <div className="flex items-start justify-between mb-4 pr-16">
                      <h3 className="text-lg font-bold text-gray-900 line-clamp-2 flex-1">
                        {item.titulo || "Sem título"}
                      </h3>
                    </div>
                    
                    {item.objeto && (
                      <p className="text-sm text-gray-600 mb-4 line-clamp-3">
                        {item.objeto}
                      </p>
                    )}

                    {/* Info de matches */}
                    {item.matches_count > 0 && (
                      <div className="flex items-center space-x-2 mb-4">
                        <FiTag className="text-indigo-500" />
                        <span className="text-xs text-gray-600">
                          {item.matches_count} {item.matches_count === 1 ? 'palavra-chave' : 'palavras-chave'} correspondente{item.matches_count > 1 ? 's' : ''}
                        </span>
                      </div>
                    )}

                    {item.link && (
                      <a
                        href={item.link}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center space-x-2 w-full justify-center px-4 py-2 bg-gradient-to-r from-yellow-500 to-orange-500 text-white rounded-lg hover:shadow-strong transition font-medium text-sm"
                      >
                        <span>Ver edital completo</span>
                        <FiExternalLink />
                      </a>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Seção de Correspondências */}
          <div>
            <div className="flex items-center justify-between mb-6">
              <div className="flex items-center space-x-3">
                <div className="bg-green-100 p-2 rounded-lg">
                  <FiTarget className="text-green-600 text-xl" />
                </div>
                <div>
                  <h2 className="text-2xl font-bold text-gray-900">Correspondências com Palavras-chave</h2>
                  <p className="text-sm text-gray-600">Licitações que correspondem às suas palavras-chave</p>
                </div>
              </div>
            </div>

            {matches.length === 0 ? (
              <div className="bg-white rounded-xl p-12 text-center shadow-soft">
                <FiTarget className="text-gray-400 text-5xl mx-auto mb-4" />
                <p className="text-gray-600 text-lg mb-2">Nenhuma correspondência encontrada</p>
                <p className="text-gray-500 text-sm">Adicione palavras-chave para receber correspondências</p>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {matches.map((item) => (
                  <div
                    key={item.match_id}
                    className="bg-white rounded-xl p-6 shadow-soft card-hover border-l-4 border-green-500"
                  >
                    <div className="flex items-start justify-between mb-4">
                      <h3 className="text-lg font-bold text-gray-900 line-clamp-2 flex-1">
                        {item.tender?.title || "Sem título"}
                      </h3>
                    </div>
                    
                    {item.tender?.body && (
                      <p className="text-sm text-gray-600 mb-4 line-clamp-3">
                        {item.tender.body}
                      </p>
                    )}

                    <div className="flex items-center space-x-2 mb-4">
                      <FiTag className="text-indigo-500" />
                      <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-indigo-100 text-indigo-700">
                        {item.keyword}
                      </span>
                    </div>

                    {item.tender?.link && (
                      <a
                        href={item.tender.link}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center space-x-2 w-full justify-center px-4 py-2 bg-gradient-to-r from-indigo-600 to-purple-600 text-white rounded-lg hover:shadow-strong transition font-medium text-sm"
                      >
                        <span>Ver edital completo</span>
                        <FiExternalLink />
                      </a>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </>
  );
}
