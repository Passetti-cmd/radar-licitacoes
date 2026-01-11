import React, { useEffect, useState } from "react";
import Navbar from "../components/navbar";
import { getUserProfile, updateUserProfile } from "../api/users";
import { useLanguage } from "../contexts/LanguageContext";
import { FiUser, FiMail, FiSave, FiCheck } from "react-icons/fi";

export default function Profile() {
  const [nome, setNome] = useState("");
  const [email, setEmail] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [success, setSuccess] = useState(false);
  const [error, setError] = useState("");
  const { t } = useLanguage();

  const token = localStorage.getItem("token") || "";

  useEffect(() => {
    const fetchProfile = async () => {
      try {
        const data = await getUserProfile(token);
        setNome(data.name);
        setEmail(data.email);
      } catch (err) {
        console.error("Erro ao carregar perfil", err);
        setError(t("profile.error"));
      } finally {
        setLoading(false);
      }
    };

    fetchProfile();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setSuccess(false);
    setSaving(true);

    try {
      await updateUserProfile(token, { name: nome, email });
      setSuccess(true);
      setTimeout(() => setSuccess(false), 3000);
    } catch (err: any) {
      console.error("Erro ao atualizar perfil", err);
      setError(err?.response?.data?.detail || t("profile.error"));
    } finally {
      setSaving(false);
    }
  };

  return (
    <>
      <Navbar />
      <div className="min-h-screen bg-gradient-secondary">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="mb-8">
            <h1 className="text-4xl font-bold text-gray-900 mb-2">
              {t("profile.title")}
            </h1>
            <p className="text-gray-600">{t("profile.subtitle")}</p>
          </div>

          <div className="bg-white rounded-2xl shadow-strong p-8 animate-fade-in">
            {loading ? (
              <div className="text-center py-12">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mx-auto mb-4"></div>
                <p className="text-gray-600">{t("profile.loading")}</p>
              </div>
            ) : (
              <>
                {/* Avatar Section */}
                <div className="flex items-center space-x-4 mb-8 pb-8 border-b border-gray-200">
                  <div className="bg-gradient-to-br from-indigo-600 to-purple-600 w-20 h-20 rounded-full flex items-center justify-center">
                    <FiUser className="text-white text-3xl" />
                  </div>
                  <div>
                    <h2 className="text-2xl font-bold text-gray-900">{nome}</h2>
                    <p className="text-gray-600">{email}</p>
                  </div>
                </div>

                {success && (
                  <div className="mb-6 p-4 bg-green-50 border border-green-200 rounded-lg flex items-center space-x-2">
                    <FiCheck className="text-green-600" />
                    <p className="text-sm text-green-700">
                      {t("profile.success")}
                    </p>
                  </div>
                )}

                {error && (
                  <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg">
                    <p className="text-sm text-red-700">{error}</p>
                  </div>
                )}

                <form onSubmit={handleSubmit} className="space-y-6">
                  <div>
                    <label className="block mb-2 text-sm font-semibold text-gray-700 flex items-center space-x-2">
                      <FiUser />
                      <span>{t("profile.name")}</span>
                    </label>
                    <input
                      type="text"
                      value={nome}
                      onChange={(e) => setNome(e.target.value)}
                      className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition outline-none"
                      placeholder={t("profile.name")}
                      required
                    />
                  </div>

                  <div>
                    <label className="block mb-2 text-sm font-semibold text-gray-700 flex items-center space-x-2">
                      <FiMail />
                      <span>{t("profile.email")}</span>
                    </label>
                    <input
                      type="email"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition outline-none"
                      placeholder="seuemail@empresa.com"
                      required
                    />
                  </div>

                  <div className="flex items-center justify-end space-x-4 pt-4">
                    <button
                      type="submit"
                      disabled={saving}
                      className="flex items-center space-x-2 px-6 py-3 bg-gradient-to-r from-indigo-600 to-purple-600 text-white font-semibold rounded-lg hover:shadow-strong transition-all disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      {saving ? (
                        <>
                          <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                          <span>{t("profile.saving")}</span>
                        </>
                      ) : (
                        <>
                          <FiSave />
                          <span>{t("profile.save")}</span>
                        </>
                      )}
                    </button>
                  </div>
                </form>
              </>
            )}
          </div>
        </div>
      </div>
    </>
  );
}
