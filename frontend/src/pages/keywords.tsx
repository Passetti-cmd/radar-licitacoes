import React, { useEffect, useState } from "react";
import { getKeywords, createKeyword, deleteKeyword } from "../api/keywords";
import Navbar from "../components/navbar";
import { useLanguage } from "../contexts/LanguageContext";
import { FiKey, FiPlus, FiX, FiTag, FiAlertCircle, FiCheck } from "react-icons/fi";

interface Keyword {
  id: number;
  keyword: string;
}

export default function Keywords() {
  const [keywords, setKeywords] = useState<Keyword[]>([]);
  const [nova, setNova] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const { t } = useLanguage();

  const token = localStorage.getItem("token") || "";

  useEffect(() => {
    const fetchData = async () => {
      try {
        const res = await getKeywords(token);
        if (!res || !Array.isArray(res.keywords)) {
          throw new Error("Resposta inválida do servidor");
        }
        setKeywords(res.keywords);
      } catch (err: any) {
        console.error("Erro ao buscar keywords", err);
        setError(err?.response?.data?.detail || t("keywords.error"));
      }
    };

    fetchData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setSuccess("");
    setLoading(true);
    
    try {
      if (!nova.trim()) {
        setError(t("keywords.placeholder"));
        setLoading(false);
        return;
      }
      
      await createKeyword(token, nova.trim());
      setNova("");
      setSuccess(t("keywords.success"));

      const res = await getKeywords(token);
      if (res && Array.isArray(res.keywords)) {
        setKeywords(res.keywords);
      }

      setTimeout(() => setSuccess(""), 3000);
    } catch (err: any) {
      console.error("Erro ao adicionar keyword", err);
      setError(err?.response?.data?.detail || t("keywords.errorAdd"));
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (keywordId: number) => {
    if (!window.confirm(t("common.confirm") + " " + t("keywords.delete") + "?")) {
      return;
    }
    
    try {
      await deleteKeyword(token, keywordId);
      const res = await getKeywords(token);
      if (res && Array.isArray(res.keywords)) {
        setKeywords(res.keywords);
      }
      setSuccess("Palavra-chave removida com sucesso!");
      setTimeout(() => setSuccess(""), 3000);
    } catch (err: any) {
      console.error("Erro ao remover keyword", err);
      setError(err?.response?.data?.detail || t("keywords.errorDelete"));
    }
  };

  return (
    <>
      <Navbar />
      <div className="min-h-screen bg-gradient-secondary">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {/* Header */}
          <div className="mb-8">
            <div className="flex items-center space-x-3 mb-2">
              <div className="bg-indigo-100 p-2 rounded-lg">
                <FiKey className="text-indigo-600 text-2xl" />
              </div>
              <div>
                <h1 className="text-4xl font-bold text-gray-900">{t("keywords.title")}</h1>
                <p className="text-gray-600">{t("keywords.subtitle")}</p>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Formulário de adicionar */}
            <div className="lg:col-span-1">
              <div className="bg-white rounded-2xl shadow-strong p-6 sticky top-24">
                <h2 className="text-xl font-bold text-gray-900 mb-4 flex items-center space-x-2">
                  <FiPlus className="text-indigo-600" />
                  <span>{t("keywords.add")}</span>
                </h2>

                {success && (
                  <div className="mb-4 p-3 bg-green-50 border border-green-200 rounded-lg flex items-center space-x-2">
                    <FiCheck className="text-green-600" />
                    <p className="text-sm text-green-700">{success}</p>
                  </div>
                )}

                {error && (
                  <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg flex items-center space-x-2">
                    <FiAlertCircle className="text-red-600" />
                    <p className="text-sm text-red-700">{error}</p>
                  </div>
                )}

                <form onSubmit={handleSubmit} className="space-y-4">
                  <div>
                    <label className="block mb-2 text-sm font-semibold text-gray-700">
                      {t("keywords.add")}
                    </label>
                    <input
                      type="text"
                      value={nova}
                      onChange={(e) => {
                        setNova(e.target.value);
                        setError("");
                        setSuccess("");
                      }}
                      className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition outline-none"
                      placeholder={t("keywords.placeholder")}
                      disabled={loading}
                    />
                    <p className="mt-1 text-xs text-gray-500">
                      {t("keywords.emptyDesc")}
                    </p>
                  </div>

                  <button
                    type="submit"
                    disabled={loading}
                    className="w-full flex items-center justify-center space-x-2 py-3 bg-gradient-to-r from-indigo-600 to-purple-600 text-white font-semibold rounded-lg hover:shadow-strong transition-all disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {loading ? (
                      <>
                        <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                        <span>{t("keywords.adding")}</span>
                      </>
                    ) : (
                      <>
                        <FiPlus />
                        <span>{t("keywords.addButton")}</span>
                      </>
                    )}
                  </button>
                </form>
              </div>
            </div>

            {/* Lista de palavras-chave */}
            <div className="lg:col-span-2">
              <div className="bg-white rounded-2xl shadow-strong p-6">
                <div className="flex items-center justify-between mb-6">
                  <div>
                    <h2 className="text-2xl font-bold text-gray-900 flex items-center space-x-2">
                      <FiTag />
                      <span>{t("keywords.title")}</span>
                    </h2>
                    <p className="text-sm text-gray-600 mt-1">
                      {keywords.length} {keywords.length === 1 ? t("dashboard.keyword") : t("dashboard.keywords")}
                    </p>
                  </div>
                </div>

                {keywords.length > 0 ? (
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {keywords.map((kw) => (
                      <div
                        key={kw.id}
                        className="group flex items-center justify-between bg-gradient-to-br from-indigo-50 to-purple-50 p-4 rounded-xl border border-indigo-100 hover:shadow-soft transition-all card-hover"
                      >
                        <div className="flex items-center space-x-3 flex-1">
                          <div className="bg-indigo-100 p-2 rounded-lg">
                            <FiTag className="text-indigo-600" />
                          </div>
                          <span className="text-gray-900 font-semibold text-lg">{kw.keyword}</span>
                        </div>
                        <button
                          onClick={() => handleDelete(kw.id)}
                          className="opacity-0 group-hover:opacity-100 p-2 text-red-500 hover:bg-red-50 rounded-lg transition-all"
                          title={t("keywords.delete")}
                        >
                          <FiX className="text-xl" />
                        </button>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="text-center py-12">
                    <div className="bg-gray-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                      <FiKey className="text-gray-400 text-3xl" />
                    </div>
                    <p className="text-gray-600 text-lg mb-2">{t("keywords.empty")}</p>
                    <p className="text-gray-500 text-sm">
                      {t("keywords.emptyDesc")}
                    </p>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
