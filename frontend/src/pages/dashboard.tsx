// frontend/src/pages/Dashboard.tsx

import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getMelhoresPropostas, executarScraper } from "../api/licitacoes";
import { getMatches } from "../api/matches";
import {
  favoritarLicitacao,
  desfavoritarLicitacao,
  arquivarLicitacao,
  desarquivarLicitacao,
  ignorarLicitacao,
  designorarLicitacao,
  obterAcoesLicitacao,
  listarArquivadas,
  listarIgnoradas,
  ActionsStatus,
} from "../api/actions";
import Navbar from "../components/navbar";
import { useLanguage } from "../contexts/LanguageContext";
import {
  FiSearch,
  FiTarget,
  FiRefreshCw,
  FiExternalLink,
  FiTag,
  FiStar,
  FiAward,
  FiHeart,
  FiArchive,
  FiX,
} from "react-icons/fi";

export default function Dashboard() {
  const [melhoresPropostas, setMelhoresPropostas] = useState<any[]>([]);
  const [matches, setMatches] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [totalPropostas, setTotalPropostas] = useState(0);
  const [totalMatches, setTotalMatches] = useState(0);
  const [acoesStatus, setAcoesStatus] = useState<Record<number, ActionsStatus>>(
    {}
  );
  const [loadingActions, setLoadingActions] = useState<Record<number, boolean>>(
    {}
  );
  const [licitacoesArquivadas, setLicitacoesArquivadas] = useState<any[]>([]);
  const [licitacoesIgnoradas, setLicitacoesIgnoradas] = useState<any[]>([]);
  const [abaAtiva, setAbaAtiva] = useState<
    "todas" | "favoritas" | "arquivadas" | "ignoradas"
  >("todas");
  const navigate = useNavigate();
  const { t } = useLanguage();

  const fetchData = async (showRefreshing = false) => {
    try {
      const token = localStorage.getItem("token") || "";
      if (!token) {
        alert(t("dashboard.loginRequired"));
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

      console.log("Propostas recebidas:", propostas);
      console.log("Matches recebidos (raw):", matchesList);

      // Verifica a estrutura dos matches
      if (matchesList.length > 0) {
        console.log("Primeiro match (exemplo):", matchesList[0]);
        console.log("Estrutura do tender:", matchesList[0]?.tender);
      }

      // Mantém a estrutura original dos matches (com tender dentro)
      // Não precisa formatar, pois o backend já retorna no formato correto
      setMelhoresPropostas(propostas);
      setMatches(matchesList);
      setTotalPropostas(propostasData?.total || propostas.length);
      setTotalMatches(matchesData?.total || matchesList.length);

      // Carrega status de ações para todas as licitações principais primeiro
      const todasLicitacoes = [...propostas, ...matchesList];
      await carregarAcoesStatus(todasLicitacoes);

      // Carrega licitações arquivadas e ignoradas (que já carregam seus próprios status)
      await carregarLicitacoesArquivadas(token);
      await carregarLicitacoesIgnoradas(token);
    } catch (error: any) {
      console.error("Erro ao buscar dados:", error);
      if (error?.response?.status === 401) {
        alert(t("dashboard.sessionExpired"));
        localStorage.removeItem("token");
        navigate("/");
      }
    } finally {
      setRefreshing(false);
    }
  };

  const carregarAcoesStatus = async (licitacoes: any[]) => {
    const token = localStorage.getItem("token");
    if (!token) return;

    const statusMap: Record<number, ActionsStatus> = {};

    for (const lic of licitacoes) {
      const tenderId = lic.id || lic.tender?.id;
      if (!tenderId) continue;

      try {
        const status = await obterAcoesLicitacao(token, tenderId);
        statusMap[tenderId] = status;
      } catch (error) {
        // Ignora erros individuais
      }
    }

    // Faz merge com o estado existente ao invés de sobrescrever
    setAcoesStatus((prev) => ({ ...prev, ...statusMap }));
  };

  const carregarLicitacoesArquivadas = async (token: string) => {
    try {
      const data = await listarArquivadas(token, 100, 0);
      // Garante que temos apenas arquivadas, formatadas corretamente
      const arquivadas = (data.licitacoes || []).map((lic: any) => ({
        id: lic.id,
        titulo: lic.titulo || lic.title || "Sem título",
        title: lic.titulo || lic.title || "Sem título",
        objeto: lic.objeto || lic.body || "",
        body: lic.objeto || lic.body || "",
        link: lic.link,
        orgao: lic.orgao,
        modalidade: lic.modalidade,
        valor_estimado: lic.valor_estimado,
        cidade: lic.cidade,
        estado: lic.estado,
        situacao: lic.situacao,
      }));
      setLicitacoesArquivadas(arquivadas);
      // Carrega status das arquivadas também
      if (arquivadas.length > 0) {
        await carregarAcoesStatus(arquivadas);
      }
    } catch (error) {
      console.error("Erro ao carregar arquivadas:", error);
      setLicitacoesArquivadas([]);
    }
  };

  const carregarLicitacoesIgnoradas = async (token: string) => {
    try {
      const data = await listarIgnoradas(token, 100, 0);
      // Garante que temos apenas ignoradas, formatadas corretamente
      const ignoradas = (data.licitacoes || []).map((lic: any) => ({
        id: lic.id,
        titulo: lic.titulo || lic.title || "Sem título",
        title: lic.titulo || lic.title || "Sem título",
        objeto: lic.objeto || lic.body || "",
        body: lic.objeto || lic.body || "",
        link: lic.link,
        orgao: lic.orgao,
        modalidade: lic.modalidade,
        valor_estimado: lic.valor_estimado,
        cidade: lic.cidade,
        estado: lic.estado,
        situacao: lic.situacao,
      }));
      setLicitacoesIgnoradas(ignoradas);
      // Carrega status das ignoradas também
      if (ignoradas.length > 0) {
        await carregarAcoesStatus(ignoradas);
      }
    } catch (error) {
      console.error("Erro ao carregar ignoradas:", error);
      setLicitacoesIgnoradas([]);
    }
  };

  const handleAction = async (
    tenderId: number,
    action: "favoritar" | "arquivar" | "ignorar",
    isActive: boolean
  ) => {
    const token = localStorage.getItem("token");
    if (!token) return;

    setLoadingActions((prev) => ({ ...prev, [tenderId]: true }));

    try {
      if (action === "favoritar") {
        if (isActive) {
          await desfavoritarLicitacao(token, tenderId);
        } else {
          await favoritarLicitacao(token, tenderId);
        }
        // Atualiza status local
        const newStatus = await obterAcoesLicitacao(token, tenderId);
        setAcoesStatus((prev) => ({ ...prev, [tenderId]: newStatus }));
      } else if (action === "arquivar") {
        if (isActive) {
          await desarquivarLicitacao(token, tenderId);
          // Remove da lista de arquivadas
          setLicitacoesArquivadas((prev) =>
            prev.filter((l) => l.id !== tenderId)
          );
        } else {
          await arquivarLicitacao(token, tenderId);
          // Remove das listas principais
          setMelhoresPropostas((prev) => prev.filter((l) => l.id !== tenderId));
          setMatches((prev) =>
            prev.filter((m) => {
              const matchId = m.tender?.id || m.id;
              return matchId !== tenderId;
            })
          );
          // Recarrega arquivadas para ter a nova licitação na lista
          await carregarLicitacoesArquivadas(token);
        }
        // Atualiza status local
        const newStatus = await obterAcoesLicitacao(token, tenderId);
        setAcoesStatus((prev) => ({ ...prev, [tenderId]: newStatus }));
      } else if (action === "ignorar") {
        if (isActive) {
          await designorarLicitacao(token, tenderId);
          // Remove da lista de ignoradas
          setLicitacoesIgnoradas((prev) =>
            prev.filter((l) => l.id !== tenderId)
          );
        } else {
          await ignorarLicitacao(token, tenderId);
          // Remove das listas principais
          setMelhoresPropostas((prev) => prev.filter((l) => l.id !== tenderId));
          setMatches((prev) =>
            prev.filter((m) => {
              const matchId = m.tender?.id || m.id;
              return matchId !== tenderId;
            })
          );
          // Recarrega ignoradas para ter a nova licitação na lista (e remover a mais antiga se passar de 10)
          await carregarLicitacoesIgnoradas(token);
        }
        // Atualiza status local
        const newStatus = await obterAcoesLicitacao(token, tenderId);
        setAcoesStatus((prev) => ({ ...prev, [tenderId]: newStatus }));
      }
    } catch (error: any) {
      console.error(`Erro ao ${action}:`, error);
      alert(`Erro ao ${action} licitação. Tente novamente.`);
    } finally {
      setLoadingActions((prev) => ({ ...prev, [tenderId]: false }));
    }
  };

  // Filtra licitações baseado na aba ativa e status
  const licitacoesFiltradas = () => {
    if (abaAtiva === "arquivadas") {
      // Retorna APENAS as arquivadas (sem misturar com outras)
      // Garante que retorna apenas o array de arquivadas, sem nenhuma outra licitação
      return licitacoesArquivadas || [];
    } else if (abaAtiva === "ignoradas") {
      // Retorna APENAS as ignoradas (sem misturar com outras)
      // Garante que retorna apenas o array de ignoradas, sem nenhuma outra licitação
      return licitacoesIgnoradas || [];
    } else if (abaAtiva === "favoritas") {
      // Filtra apenas favoritas das listas principais (não arquivadas nem ignoradas)
      const todas = [
        ...melhoresPropostas,
        ...matches.map((m) => m.tender || m),
      ];
      const idsArquivadas = new Set(licitacoesArquivadas.map((l) => l.id));
      const idsIgnoradas = new Set(licitacoesIgnoradas.map((l) => l.id));

      return todas.filter((item) => {
        const id = item.id || item.tender?.id;
        if (!id) return false;
        // Deve ser favorita E não estar nas listas de arquivadas/ignoradas
        const status = acoesStatus[id];
        return (
          status?.favorited === true &&
          !idsArquivadas.has(id) &&
          !idsIgnoradas.has(id) &&
          status?.archived !== true &&
          status?.ignored !== true
        );
      });
    } else {
      // 'todas' - remove arquivadas e ignoradas
      const todas = [
        ...melhoresPropostas,
        ...matches.map((m) => m.tender || m),
      ];
      const idsArquivadas = new Set(licitacoesArquivadas.map((l) => l.id));
      const idsIgnoradas = new Set(licitacoesIgnoradas.map((l) => l.id));

      return todas.filter((item) => {
        const id = item.id || item.tender?.id;
        if (!id) return false;
        // Não deve estar nas listas de arquivadas/ignoradas
        const naoArquivada = !idsArquivadas.has(id);
        const naoIgnorada = !idsIgnoradas.has(id);
        const status = acoesStatus[id];
        const statusOk = status?.archived !== true && status?.ignored !== true;
        return naoArquivada && naoIgnorada && statusOk;
      });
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
        alert(t("dashboard.loginRequired"));
        return navigate("/");
      }

      await executarScraper(token);

      // Aguarda um pouco e busca os dados atualizados
      setTimeout(() => {
        fetchData();
      }, 2000);
    } catch (err: any) {
      console.error("Erro ao executar o robô", err);
      alert(err?.response?.data?.detail || t("dashboard.scraperError"));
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
                <h1 className="text-4xl font-bold text-gray-900 mb-2">
                  {t("dashboard.title")}
                </h1>
                <p className="text-gray-600">{t("dashboard.subtitle")}</p>
              </div>
              <div className="flex gap-3">
                <button
                  onClick={() => fetchData(true)}
                  disabled={refreshing}
                  className="flex items-center space-x-2 px-4 py-2 bg-white text-gray-700 rounded-lg shadow-soft hover:shadow-strong transition-all disabled:opacity-50"
                >
                  <FiRefreshCw
                    className={`${refreshing ? "animate-spin" : ""}`}
                  />
                  <span>{t("dashboard.refresh")}</span>
                </button>
                <button
                  onClick={handleRunScraper}
                  disabled={loading}
                  className="flex items-center space-x-2 px-6 py-2 bg-gradient-to-r from-indigo-600 to-purple-600 text-white rounded-lg shadow-soft hover:shadow-strong transition-all disabled:opacity-50 font-semibold"
                >
                  <FiSearch className={loading ? "animate-spin" : ""} />
                  <span>
                    {loading ? t("dashboard.searching") : t("dashboard.search")}
                  </span>
                </button>
              </div>
            </div>

            {/* Cards de estatísticas */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
              <div className="bg-white rounded-xl p-6 shadow-soft card-hover">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600 mb-1">
                      {t("dashboard.bestProposals")}
                    </p>
                    <p className="text-3xl font-bold text-gray-900">
                      {melhoresPropostas.length}
                    </p>
                    {totalPropostas > melhoresPropostas.length && (
                      <p className="text-xs text-gray-500 mt-1">
                        {t("dashboard.showing")} {melhoresPropostas.length}{" "}
                        {t("dashboard.of")} {totalPropostas}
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
                    <p className="text-sm text-gray-600 mb-1">
                      {t("dashboard.correspondences")}
                    </p>
                    <p className="text-3xl font-bold text-gray-900">
                      {matches.length}
                    </p>
                    {totalMatches > matches.length && (
                      <p className="text-xs text-gray-500 mt-1">
                        {t("dashboard.showing")} {matches.length}{" "}
                        {t("dashboard.of")} {totalMatches}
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
                    <p className="text-sm text-gray-600 mb-1">
                      {t("dashboard.scoreAverage")}
                    </p>
                    <p className="text-3xl font-bold text-gray-900">
                      {melhoresPropostas.length > 0
                        ? `${Math.round(
                            melhoresPropostas.reduce(
                              (acc, p) => acc + (p.score || 0),
                              0
                            ) / melhoresPropostas.length
                          )}`
                        : "0"}
                    </p>
                  </div>
                  <div className="bg-purple-100 p-3 rounded-lg">
                    <FiAward className="text-purple-600 text-2xl" />
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Abas de navegação */}
          <div className="mb-6 bg-white rounded-xl p-2 shadow-soft">
            <div className="flex space-x-2">
              <button
                onClick={() => setAbaAtiva("todas")}
                className={`flex-1 px-4 py-2 rounded-lg font-medium transition ${
                  abaAtiva === "todas"
                    ? "bg-gradient-to-r from-blue-500 to-indigo-600 text-white shadow-md"
                    : "bg-gray-100 text-gray-700 hover:bg-gray-200"
                }`}
              >
                {t("dashboard.all")}
              </button>
              <button
                onClick={() => setAbaAtiva("favoritas")}
                className={`flex-1 px-4 py-2 rounded-lg font-medium transition ${
                  abaAtiva === "favoritas"
                    ? "bg-gradient-to-r from-red-500 to-pink-600 text-white shadow-md"
                    : "bg-gray-100 text-gray-700 hover:bg-gray-200"
                }`}
              >
                <FiHeart className="inline mr-2" />
                {t("dashboard.favorites")}
              </button>
              <button
                onClick={() => setAbaAtiva("arquivadas")}
                className={`flex-1 px-4 py-2 rounded-lg font-medium transition ${
                  abaAtiva === "arquivadas"
                    ? "bg-gradient-to-r from-blue-500 to-cyan-600 text-white shadow-md"
                    : "bg-gray-100 text-gray-700 hover:bg-gray-200"
                }`}
              >
                <FiArchive className="inline mr-2" />
                {t("dashboard.archivedTab")}
              </button>
              <button
                onClick={() => setAbaAtiva("ignoradas")}
                className={`flex-1 px-4 py-2 rounded-lg font-medium transition ${
                  abaAtiva === "ignoradas"
                    ? "bg-gradient-to-r from-gray-500 to-gray-600 text-white shadow-md"
                    : "bg-gray-100 text-gray-700 hover:bg-gray-200"
                }`}
              >
                <FiX className="inline mr-2" />
                {t("dashboard.ignoredTab")}
              </button>
            </div>
          </div>

          {/* Seção de Melhores Propostas / Lista Filtrada */}
          <div className="mb-8">
            <div className="flex items-center justify-between mb-6">
              <div className="flex items-center space-x-3">
                <div className="bg-gradient-to-br from-yellow-100 to-orange-100 p-2 rounded-lg">
                  <FiStar className="text-yellow-600 text-xl" />
                </div>
                <div>
                  <h2 className="text-2xl font-bold text-gray-900">
                    {abaAtiva === "favoritas" && t("dashboard.favoritesTitle")}
                    {abaAtiva === "arquivadas" && t("dashboard.archivedTitle")}
                    {abaAtiva === "ignoradas" && t("dashboard.ignoredTitle")}
                    {abaAtiva === "todas" && t("dashboard.bestProposals")}
                  </h2>
                  <p className="text-sm text-gray-600">
                    {abaAtiva === "favoritas" &&
                      t("dashboard.favoritesSubtitle")}
                    {abaAtiva === "arquivadas" &&
                      t("dashboard.archivedSubtitle")}
                    {abaAtiva === "ignoradas" && t("dashboard.ignoredSubtitle")}
                    {abaAtiva === "todas" && t("dashboard.allSubtitle")}
                  </p>
                </div>
              </div>
            </div>

            {licitacoesFiltradas().length === 0 ? (
              <div className="bg-white rounded-xl p-12 text-center shadow-soft">
                <FiStar className="text-gray-400 text-5xl mx-auto mb-4" />
                <p className="text-gray-600 text-lg mb-2">
                  {abaAtiva === "favoritas" && t("dashboard.noFavorites")}
                  {abaAtiva === "arquivadas" && t("dashboard.noArchived")}
                  {abaAtiva === "ignoradas" && t("dashboard.noIgnored")}
                  {abaAtiva === "todas" && t("dashboard.noProposals")}
                </p>
                <p className="text-gray-500 text-sm">
                  {abaAtiva === "todas" && t("dashboard.noProposalsHint")}
                  {abaAtiva !== "todas" && t("dashboard.useActionsHint")}
                </p>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {licitacoesFiltradas().map((item, index) => {
                  const itemId = item.id || item.tender?.id || index;
                  return (
                    <div
                      key={itemId}
                      className={`bg-white rounded-xl p-6 shadow-soft card-hover border-l-4 relative ${
                        abaAtiva === "arquivadas"
                          ? "border-blue-500"
                          : abaAtiva === "ignoradas"
                          ? "border-gray-500"
                          : abaAtiva === "favoritas"
                          ? "border-red-500"
                          : "border-yellow-500"
                      }`}
                    >
                      {/* Badge de score (apenas se não for arquivada/ignorada) */}
                      {abaAtiva === "todas" && item.score && (
                        <div className="absolute top-4 right-4">
                          <div className="bg-gradient-to-br from-yellow-400 to-orange-500 text-white px-3 py-1 rounded-full text-xs font-bold flex items-center space-x-1">
                            <FiStar className="text-xs" />
                            <span>{item.score?.toFixed(0) || 0}</span>
                          </div>
                        </div>
                      )}

                      <div className="flex items-start justify-between mb-4 pr-16">
                        <h3 className="text-lg font-bold text-gray-900 line-clamp-2 flex-1">
                          {item.titulo || item.title || "Sem título"}
                        </h3>
                      </div>

                      {(item.objeto || item.body) && (
                        <p className="text-sm text-gray-600 mb-4 line-clamp-3">
                          {item.objeto || item.body}
                        </p>
                      )}

                      {/* Info de matches */}
                      {item.matches_count > 0 && (
                        <div className="flex items-center space-x-2 mb-4">
                          <FiTag className="text-indigo-500" />
                          <span className="text-xs text-gray-600">
                            {item.matches_count}{" "}
                            {item.matches_count === 1
                              ? t("dashboard.keyword")
                              : t("dashboard.keywords")}{" "}
                            {item.matches_count === 1
                              ? t("dashboard.matchesCount")
                              : t("dashboard.matchesCountPlural")}
                          </span>
                        </div>
                      )}

                      {/* Botões de ação */}
                      <div className="flex items-center space-x-2 mb-4">
                        <button
                          onClick={() =>
                            handleAction(
                              itemId,
                              "favoritar",
                              acoesStatus[itemId]?.favorited || false
                            )
                          }
                          disabled={loadingActions[itemId]}
                          className={`flex-1 flex items-center justify-center space-x-2 px-3 py-2 rounded-lg text-sm font-medium transition ${
                            acoesStatus[itemId]?.favorited
                              ? "bg-red-100 text-red-600 hover:bg-red-200"
                              : "bg-gray-100 text-gray-600 hover:bg-gray-200"
                          }`}
                          title={
                            acoesStatus[itemId]?.favorited
                              ? "Remover dos favoritos"
                              : "Adicionar aos favoritos"
                          }
                        >
                          <FiHeart
                            className={
                              acoesStatus[itemId]?.favorited
                                ? "fill-current"
                                : ""
                            }
                          />
                          <span>
                            {acoesStatus[itemId]?.favorited
                              ? t("dashboard.favorited")
                              : t("dashboard.favorite")}
                          </span>
                        </button>
                        <button
                          onClick={() =>
                            handleAction(
                              itemId,
                              "arquivar",
                              acoesStatus[itemId]?.archived || false
                            )
                          }
                          disabled={loadingActions[itemId]}
                          className={`flex-1 flex items-center justify-center space-x-2 px-3 py-2 rounded-lg text-sm font-medium transition ${
                            acoesStatus[itemId]?.archived
                              ? "bg-blue-100 text-blue-600 hover:bg-blue-200"
                              : "bg-gray-100 text-gray-600 hover:bg-gray-200"
                          }`}
                          title={
                            acoesStatus[itemId]?.archived
                              ? t("dashboard.unarchive")
                              : t("dashboard.archive")
                          }
                        >
                          <FiArchive
                            className={
                              acoesStatus[itemId]?.archived
                                ? "fill-current"
                                : ""
                            }
                          />
                          <span>
                            {acoesStatus[itemId]?.archived
                              ? t("dashboard.archived")
                              : t("dashboard.archive")}
                          </span>
                        </button>
                        <button
                          onClick={() =>
                            handleAction(
                              itemId,
                              "ignorar",
                              acoesStatus[itemId]?.ignored || false
                            )
                          }
                          disabled={loadingActions[itemId]}
                          className={`flex-1 flex items-center justify-center space-x-2 px-3 py-2 rounded-lg text-sm font-medium transition ${
                            acoesStatus[itemId]?.ignored
                              ? "bg-gray-200 text-gray-700 hover:bg-gray-300"
                              : "bg-gray-100 text-gray-600 hover:bg-gray-200"
                          }`}
                          title={
                            acoesStatus[itemId]?.ignored
                              ? t("dashboard.unignore")
                              : t("dashboard.ignore")
                          }
                        >
                          <FiX
                            className={
                              acoesStatus[itemId]?.ignored ? "fill-current" : ""
                            }
                          />
                          <span>
                            {acoesStatus[itemId]?.ignored
                              ? t("dashboard.ignored")
                              : t("dashboard.ignore")}
                          </span>
                        </button>
                      </div>

                      {(item.link || item.tender?.link) && (
                        <a
                          href={item.link || item.tender?.link}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="inline-flex items-center space-x-2 w-full justify-center px-4 py-2 bg-gradient-to-r from-yellow-500 to-orange-500 text-white rounded-lg hover:shadow-strong transition font-medium text-sm"
                        >
                          <span>{t("dashboard.viewFull")}</span>
                          <FiExternalLink />
                        </a>
                      )}
                    </div>
                  );
                })}
              </div>
            )}
          </div>

          {/* Seção de Correspondências (apenas na aba "todas") */}
          {abaAtiva === "todas" && (
            <div>
              <div className="flex items-center justify-between mb-6">
                <div className="flex items-center space-x-3">
                  <div className="bg-green-100 p-2 rounded-lg">
                    <FiTarget className="text-green-600 text-xl" />
                  </div>
                  <div>
                    <h2 className="text-2xl font-bold text-gray-900">
                      Correspondências com Palavras-chave
                    </h2>
                    <p className="text-sm text-gray-600">
                      Licitações que correspondem às suas palavras-chave
                    </p>
                  </div>
                </div>
              </div>

              {matches.length === 0 ? (
                <div className="bg-white rounded-xl p-12 text-center shadow-soft">
                  <FiTarget className="text-gray-400 text-5xl mx-auto mb-4" />
                  <p className="text-gray-600 text-lg mb-2">
                    Nenhuma correspondência encontrada
                  </p>
                  <p className="text-gray-500 text-sm">
                    Adicione palavras-chave para receber correspondências
                  </p>
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                  {matches.map((item: any, index: number) => {
                    // Garante que temos os dados do tender
                    const tender = item.tender || item;
                    const matchId = item.match_id || item.id || index;

                    return (
                      <div
                        key={matchId}
                        className="bg-white rounded-xl p-6 shadow-soft card-hover border-l-4 border-green-500"
                      >
                        <div className="flex items-start justify-between mb-4">
                          <h3 className="text-lg font-bold text-gray-900 line-clamp-2 flex-1">
                            {tender.title || tender.titulo || "Sem título"}
                          </h3>
                        </div>

                        {(tender.body || tender.objeto) && (
                          <p className="text-sm text-gray-600 mb-4 line-clamp-3">
                            {tender.body || tender.objeto}
                          </p>
                        )}

                        {item.keyword && (
                          <div className="flex items-center space-x-2 mb-4">
                            <FiTag className="text-indigo-500" />
                            <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-indigo-100 text-indigo-700">
                              {item.keyword}
                            </span>
                          </div>
                        )}

                        {/* Botões de ação */}
                        <div className="flex items-center space-x-2 mb-4">
                          <button
                            onClick={() =>
                              handleAction(
                                tender.id || matchId,
                                "favoritar",
                                acoesStatus[tender.id || matchId]?.favorited ||
                                  false
                              )
                            }
                            disabled={loadingActions[tender.id || matchId]}
                            className={`flex-1 flex items-center justify-center space-x-2 px-3 py-2 rounded-lg text-sm font-medium transition ${
                              acoesStatus[tender.id || matchId]?.favorited
                                ? "bg-red-100 text-red-600 hover:bg-red-200"
                                : "bg-gray-100 text-gray-600 hover:bg-gray-200"
                            }`}
                          >
                            <FiHeart
                              className={
                                acoesStatus[tender.id || matchId]?.favorited
                                  ? "fill-current"
                                  : ""
                              }
                            />
                            <span>
                              {acoesStatus[tender.id || matchId]?.favorited
                                ? "Favorito"
                                : "Favoritar"}
                            </span>
                          </button>
                          <button
                            onClick={() =>
                              handleAction(
                                tender.id || matchId,
                                "arquivar",
                                acoesStatus[tender.id || matchId]?.archived ||
                                  false
                              )
                            }
                            disabled={loadingActions[tender.id || matchId]}
                            className={`flex-1 flex items-center justify-center space-x-2 px-3 py-2 rounded-lg text-sm font-medium transition ${
                              acoesStatus[tender.id || matchId]?.archived
                                ? "bg-blue-100 text-blue-600 hover:bg-blue-200"
                                : "bg-gray-100 text-gray-600 hover:bg-gray-200"
                            }`}
                          >
                            <FiArchive
                              className={
                                acoesStatus[tender.id || matchId]?.archived
                                  ? "fill-current"
                                  : ""
                              }
                            />
                            <span>
                              {acoesStatus[tender.id || matchId]?.archived
                                ? "Arquivado"
                                : "Arquivar"}
                            </span>
                          </button>
                          <button
                            onClick={() =>
                              handleAction(
                                tender.id || matchId,
                                "ignorar",
                                acoesStatus[tender.id || matchId]?.ignored ||
                                  false
                              )
                            }
                            disabled={loadingActions[tender.id || matchId]}
                            className={`flex-1 flex items-center justify-center space-x-2 px-3 py-2 rounded-lg text-sm font-medium transition ${
                              acoesStatus[tender.id || matchId]?.ignored
                                ? "bg-gray-200 text-gray-700 hover:bg-gray-300"
                                : "bg-gray-100 text-gray-600 hover:bg-gray-200"
                            }`}
                          >
                            <FiX
                              className={
                                acoesStatus[tender.id || matchId]?.ignored
                                  ? "fill-current"
                                  : ""
                              }
                            />
                            <span>
                              {acoesStatus[tender.id || matchId]?.ignored
                                ? "Ignorado"
                                : "Ignorar"}
                            </span>
                          </button>
                        </div>

                        {(tender.link || item.link) && (
                          <a
                            href={tender.link || item.link}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center space-x-2 w-full justify-center px-4 py-2 bg-gradient-to-r from-indigo-600 to-purple-600 text-white rounded-lg hover:shadow-strong transition font-medium text-sm"
                          >
                            <span>{t("dashboard.viewFull")}</span>
                            <FiExternalLink />
                          </a>
                        )}
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </>
  );
}
