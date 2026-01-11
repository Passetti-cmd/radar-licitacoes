import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { buscarLicitacoesFiltradas, FiltrosLicitacoes, LicitacaoFiltrada } from "../api/filtros";
import Navbar from "../components/navbar";
import { useLanguage } from "../contexts/LanguageContext";
import {
  FiFilter,
  FiSearch,
  FiX,
  FiMapPin,
  FiDollarSign,
  FiTag,
  FiCalendar,
  FiExternalLink,
  FiRefreshCw,
  FiArrowUp,
  FiArrowDown,
} from "react-icons/fi";

const ESTADOS_BRASIL = [
  "AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA",
  "MT", "MS", "MG", "PA", "PB", "PR", "PE", "PI", "RJ", "RN",
  "RS", "RO", "RR", "SC", "SP", "SE", "TO"
];

const CATEGORIAS = [
  { value: "ti", label: "TI / Tecnologia" },
  { value: "saude", label: "Saúde" },
  { value: "servicos", label: "Serviços" },
  { value: "obras", label: "Obras / Construção" },
];

const MODALIDADES = [
  "Pregão",
  "Dispensa",
  "RDC",
  "Concorrência",
  "Tomada de Preços",
  "Inexigibilidade",
];

const SITUACOES = [
  { value: "aberta", label: "Aberta" },
  { value: "suspensa", label: "Suspensa" },
  { value: "concluida", label: "Concluída" },
];

const TIPOS_EMPRESA = [
  { value: "mei", label: "MEI (até R$ 81.000)" },
  { value: "me", label: "ME (até R$ 360.000)" },
  { value: "epp", label: "EPP (até R$ 4.800.000)" },
];

export default function Filtros() {
  const navigate = useNavigate();
  const { t } = useLanguage();
  const [loading, setLoading] = useState(false);
  const [licitacoes, setLicitacoes] = useState<LicitacaoFiltrada[]>([]);
  const [total, setTotal] = useState(0);
  const [pagina, setPagina] = useState(1);
  const [totalPaginas, setTotalPaginas] = useState(1);
  const [mostrarFiltros, setMostrarFiltros] = useState(true);

  const [filtros, setFiltros] = useState<FiltrosLicitacoes>({
    pagina: 1,
    por_pagina: 20,
    ordenar_por: "score",
    ordem: "desc",
  });

  // Busca inicial ao carregar a página
  useEffect(() => {
    const token = localStorage.getItem("token");
    if (!token) {
      navigate("/");
      return;
    }
    // Busca todas as licitações do usuário ao carregar (sem filtros específicos)
    buscarLicitacoes(token);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const buscarLicitacoes = async (token: string) => {
    setLoading(true);
    try {
      const resultado = await buscarLicitacoesFiltradas(token, filtros);
      setLicitacoes(resultado.licitacoes);
      setTotal(resultado.total);
      setPagina(resultado.pagina);
      setTotalPaginas(resultado.total_paginas);
    } catch (error) {
      console.error("Erro ao buscar licitações:", error);
    } finally {
      setLoading(false);
    }
  };

  const aplicarFiltros = async () => {
    setFiltros(prev => ({ ...prev, pagina: 1 }));
    const token = localStorage.getItem("token");
    if (token) {
      await buscarLicitacoes(token);
    }
  };

  // Busca quando mudar paginação ou ordenação (mas não quando mudar outros filtros)
  useEffect(() => {
    const token = localStorage.getItem("token");
    if (token && (filtros.pagina ?? 1) > 0) {
      // Só busca se já tiver feito uma busca inicial (evita loop infinito)
      if (total > 0 || licitacoes.length > 0) {
        buscarLicitacoes(token);
      }
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [filtros.pagina, filtros.por_pagina, filtros.ordenar_por, filtros.ordem]);

  const limparFiltros = () => {
    setFiltros({
      pagina: 1,
      por_pagina: 20,
      ordenar_por: "score",
      ordem: "desc",
    });
  };

  const formatarValor = (valor: number | null) => {
    if (!valor) return "N/A";
    return new Intl.NumberFormat("pt-BR", {
      style: "currency",
      currency: "BRL",
    }).format(valor);
  };

  return (
    <div className="min-h-screen bg-gradient-secondary">
      <Navbar />
      <div className="container mx-auto px-4 py-8 max-w-7xl">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900 mb-2 flex items-center gap-2">
            <FiFilter className="text-indigo-600" />
            {t("filters.title")}
          </h1>
          <p className="text-gray-600">
            {t("filters.subtitle")}
          </p>
        </div>

        {/* Painel de Filtros */}
        <div className="bg-white rounded-xl shadow-soft p-6 mb-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-semibold text-gray-900">{t("filters.title")}</h2>
            <button
              onClick={() => setMostrarFiltros(!mostrarFiltros)}
              className="text-indigo-600 hover:text-indigo-700 flex items-center gap-2"
            >
              {mostrarFiltros ? <FiX /> : <FiFilter />}
              {mostrarFiltros ? t("common.close") : t("common.edit")} {t("nav.filters")}
            </button>
          </div>

          {mostrarFiltros && (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {/* Palavra-chave */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  {t("filters.keyword")}
                </label>
                <input
                  type="text"
                  value={filtros.palavra_chave || ""}
                  onChange={(e) => setFiltros({ ...filtros, palavra_chave: e.target.value })}
                  placeholder={t("filters.keyword")}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                />
              </div>

              {/* Órgão */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Órgão Comprador
                </label>
                <input
                  type="text"
                  value={filtros.orgao || ""}
                  onChange={(e) => setFiltros({ ...filtros, orgao: e.target.value })}
                  placeholder="Nome do órgão..."
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                />
              </div>

              {/* Categoria */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  {t("filters.category")}
                </label>
                <select
                  value={filtros.categoria || ""}
                  onChange={(e) => setFiltros({ ...filtros, categoria: e.target.value || undefined })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                >
                  <option value="">Todas</option>
                  {CATEGORIAS.map((cat) => (
                    <option key={cat.value} value={cat.value}>
                      {cat.label}
                    </option>
                  ))}
                </select>
              </div>

              {/* Estado */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  {t("filters.state")}
                </label>
                <select
                  value={filtros.estado || ""}
                  onChange={(e) => setFiltros({ ...filtros, estado: e.target.value || undefined })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                >
                  <option value="">Todos</option>
                  {ESTADOS_BRASIL.map((uf) => (
                    <option key={uf} value={uf}>
                      {uf}
                    </option>
                  ))}
                </select>
              </div>

              {/* Cidade */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  {t("filters.city")}
                </label>
                <input
                  type="text"
                  value={filtros.cidade || ""}
                  onChange={(e) => setFiltros({ ...filtros, cidade: e.target.value })}
                  placeholder="Nome da cidade..."
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                />
              </div>

              {/* Modalidade */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  {t("filters.modality")}
                </label>
                <select
                  value={filtros.modalidade || ""}
                  onChange={(e) => setFiltros({ ...filtros, modalidade: e.target.value || undefined })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                >
                  <option value="">Todas</option>
                  {MODALIDADES.map((mod) => (
                    <option key={mod} value={mod}>
                      {mod}
                    </option>
                  ))}
                </select>
              </div>

              {/* Valor Mínimo */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  {t("filters.minValue")}
                </label>
                <input
                  type="number"
                  value={filtros.valor_minimo || ""}
                  onChange={(e) => setFiltros({ ...filtros, valor_minimo: e.target.value ? parseFloat(e.target.value) : undefined })}
                  placeholder="0.00"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                />
              </div>

              {/* Valor Máximo */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  {t("filters.maxValue")}
                </label>
                <input
                  type="number"
                  value={filtros.valor_maximo || ""}
                  onChange={(e) => setFiltros({ ...filtros, valor_maximo: e.target.value ? parseFloat(e.target.value) : undefined })}
                  placeholder="999999999.99"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                />
              </div>

              {/* Tipo de Empresa */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Tipo de Empresa
                </label>
                <select
                  value={filtros.tipo_empresa || ""}
                  onChange={(e) => setFiltros({ ...filtros, tipo_empresa: e.target.value || undefined })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                >
                  <option value="">Todos</option>
                  {TIPOS_EMPRESA.map((tipo) => (
                    <option key={tipo.value} value={tipo.value}>
                      {tipo.label}
                    </option>
                  ))}
                </select>
              </div>

              {/* Situação */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  {t("filters.situation")}
                </label>
                <select
                  value={filtros.situacao || ""}
                  onChange={(e) => setFiltros({ ...filtros, situacao: e.target.value || undefined })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                >
                  <option value="">Todas</option>
                  {SITUACOES.map((sit) => (
                    <option key={sit.value} value={sit.value}>
                      {sit.label}
                    </option>
                  ))}
                </select>
              </div>

              {/* Ordenar por */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Ordenar por
                </label>
                <select
                  value={filtros.ordenar_por || "score"}
                  onChange={(e) => setFiltros({ ...filtros, ordenar_por: e.target.value as "score" | "valor" | "data" })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                >
                  <option value="score">Relevância</option>
                  <option value="valor">Valor</option>
                  <option value="data">Data</option>
                </select>
              </div>

              {/* Ordem */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Ordem
                </label>
                <select
                  value={filtros.ordem || "desc"}
                  onChange={(e) => setFiltros({ ...filtros, ordem: e.target.value as "asc" | "desc" })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                >
                  <option value="desc">Maior → Menor</option>
                  <option value="asc">Menor → Maior</option>
                </select>
              </div>
            </div>
          )}

          {/* Botões de Ação */}
          <div className="flex gap-3 mt-6">
            <button
              onClick={aplicarFiltros}
              disabled={loading}
              className="flex-1 bg-indigo-600 text-white px-6 py-3 rounded-lg font-medium hover:bg-indigo-700 transition-colors disabled:opacity-50 flex items-center justify-center gap-2"
            >
              {loading ? (
                <>
                  <FiRefreshCw className="animate-spin" />
                  {t("filters.searching")}
                </>
              ) : (
                <>
                  <FiSearch />
                  {t("filters.search")}
                </>
              )}
            </button>
            <button
              onClick={limparFiltros}
              className="px-6 py-3 border border-gray-300 text-gray-700 rounded-lg font-medium hover:bg-gray-50 transition-colors flex items-center gap-2"
            >
              <FiX />
              {t("filters.clear")}
            </button>
          </div>
        </div>

        {/* Resultados */}
        <div className="bg-white rounded-xl shadow-soft p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-semibold text-gray-900">
              {t("filters.results")} ({total})
            </h2>
          </div>

          {loading ? (
            <div className="text-center py-12">
              <FiRefreshCw className="animate-spin text-indigo-600 text-4xl mx-auto mb-4" />
              <p className="text-gray-600">{t("filters.searching")}</p>
            </div>
          ) : licitacoes.length === 0 ? (
            <div className="text-center py-12">
              <FiFilter className="text-gray-400 text-5xl mx-auto mb-4" />
              <p className="text-gray-600 text-lg mb-2">
                {t("filters.noResults")}
              </p>
              <p className="text-gray-500 text-sm mb-4">
                {total === 0 
                  ? "Execute a busca de licitações no Dashboard primeiro ou ajuste os filtros"
                  : "Tente ajustar os filtros ou limpar para ver todas as licitações"}
              </p>
              {total === 0 && (
                <button
                  onClick={() => navigate("/dashboard")}
                  className="mt-4 px-6 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors"
                >
                  Ir para Dashboard
                </button>
              )}
            </div>
          ) : (
            <>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-6">
                {licitacoes.map((licitacao) => (
                  <div
                    key={licitacao.id}
                    className="bg-white border border-gray-200 rounded-xl p-6 shadow-soft card-hover"
                  >
                    <div className="flex items-start justify-between mb-3">
                      <h3 className="text-lg font-semibold text-gray-900 line-clamp-2 flex-1">
                        {licitacao.titulo}
                      </h3>
                      <span className="ml-2 px-2 py-1 bg-indigo-100 text-indigo-700 text-xs font-medium rounded">
                        {licitacao.matches_count} match{licitacao.matches_count !== 1 ? "es" : ""}
                      </span>
                    </div>

                    {licitacao.orgao && (
                      <p className="text-sm text-gray-600 mb-2">
                        <FiTag className="inline mr-1" />
                        {licitacao.orgao}
                      </p>
                    )}

                    {(licitacao.cidade || licitacao.estado) && (
                      <p className="text-sm text-gray-600 mb-2">
                        <FiMapPin className="inline mr-1" />
                        {[licitacao.cidade, licitacao.estado].filter(Boolean).join(", ")}
                      </p>
                    )}

                    {licitacao.valor_estimado_numerico && (
                      <p className="text-sm text-gray-600 mb-2">
                        <FiDollarSign className="inline mr-1" />
                        {formatarValor(licitacao.valor_estimado_numerico)}
                      </p>
                    )}

                    {licitacao.modalidade && (
                      <p className="text-sm text-gray-600 mb-2">
                        <FiCalendar className="inline mr-1" />
                        {licitacao.modalidade}
                      </p>
                    )}

                    {licitacao.objeto && (
                      <p className="text-sm text-gray-500 line-clamp-2 mb-4">
                        {licitacao.objeto}
                      </p>
                    )}

                    <a
                      href={licitacao.link}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-2 text-indigo-600 hover:text-indigo-700 font-medium text-sm"
                    >
                      {t("filters.viewDetails")}
                      <FiExternalLink />
                    </a>
                  </div>
                ))}
              </div>

              {/* Paginação */}
              {totalPaginas > 1 && (
                <div className="flex items-center justify-between border-t border-gray-200 pt-4">
                  <button
                    onClick={() => setFiltros({ ...filtros, pagina: pagina - 1 })}
                    disabled={pagina === 1}
                    className="px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
                  >
                    <FiArrowUp className="rotate-[-90deg]" />
                    Anterior
                  </button>
                  <span className="text-gray-600">
                    Página {pagina} de {totalPaginas}
                  </span>
                  <button
                    onClick={() => setFiltros({ ...filtros, pagina: pagina + 1 })}
                    disabled={pagina === totalPaginas}
                    className="px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
                  >
                    Próxima
                    <FiArrowDown className="rotate-[-90deg]" />
                  </button>
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
}

