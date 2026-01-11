// frontend/src/pages/Login.tsx

import React, { useState } from "react";
import { FiMail, FiLock, FiLogIn, FiSearch, FiShield, FiTrendingUp } from "react-icons/fi";
import { useNavigate, Link } from "react-router-dom";
import { login } from "../api/auth";
import { useLanguage } from "../contexts/LanguageContext";
import LanguageSelector from "../components/LanguageSelector";

export default function Login() {
  const [email, setEmail] = useState("");
  const [senha, setSenha] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const navigate = useNavigate();
  const { t } = useLanguage();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const res = await login(email, senha);
      localStorage.setItem("token", res.access_token);
      navigate("/dashboard");
    } catch (err: any) {
      setError(err?.response?.data?.detail || t("login.error"));
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex">
      {/* Language Selector - Top Right */}
      <div className="absolute top-4 right-4 z-50">
        <LanguageSelector />
      </div>

      {/* Left side - Branding */}
      <div className="hidden lg:flex lg:flex-1 bg-gradient-to-br from-indigo-600 via-purple-600 to-pink-600 relative overflow-hidden">
        <div className="absolute inset-0 bg-black/10"></div>
        <div className="relative z-10 flex flex-col justify-center px-12 text-white">
          <div className="mb-8">
            <div className="flex items-center space-x-3 mb-6">
              <div className="bg-white/20 backdrop-blur-sm p-3 rounded-xl">
                <FiSearch className="text-3xl" />
              </div>
              <h1 className="text-4xl font-bold">{t("login.brand.title")}</h1>
            </div>
            <p className="text-xl text-white/90 mb-8">
              {t("login.brand.subtitle")}
            </p>
          </div>

          <div className="space-y-6">
            <div className="flex items-start space-x-4">
              <div className="bg-white/20 backdrop-blur-sm p-2 rounded-lg mt-1">
                <FiTrendingUp className="text-xl" />
              </div>
              <div>
                <h3 className="font-semibold text-lg mb-1">{t("login.feature1.title")}</h3>
                <p className="text-white/80">{t("login.feature1.desc")}</p>
              </div>
            </div>

            <div className="flex items-start space-x-4">
              <div className="bg-white/20 backdrop-blur-sm p-2 rounded-lg mt-1">
                <FiShield className="text-xl" />
              </div>
              <div>
                <h3 className="font-semibold text-lg mb-1">{t("login.feature2.title")}</h3>
                <p className="text-white/80">{t("login.feature2.desc")}</p>
              </div>
            </div>
          </div>
        </div>

        {/* Decorative elements */}
        <div className="absolute top-0 right-0 w-96 h-96 bg-white/10 rounded-full -mr-48 -mt-48"></div>
        <div className="absolute bottom-0 left-0 w-96 h-96 bg-white/10 rounded-full -ml-48 -mb-48"></div>
      </div>

      {/* Right side - Login Form */}
      <div className="flex-1 flex items-center justify-center p-8 bg-gradient-secondary">
        <div className="w-full max-w-md">
          <div className="bg-white rounded-2xl shadow-strong p-8 animate-fade-in">
            {/* Mobile Logo */}
            <div className="lg:hidden flex items-center justify-center mb-8">
              <div className="bg-gradient-to-br from-indigo-600 to-purple-600 p-3 rounded-xl">
                <FiSearch className="text-white text-2xl" />
              </div>
              <h1 className="text-2xl font-bold text-gradient ml-3">{t("login.brand.title")}</h1>
            </div>

            <div className="mb-8">
              <h2 className="text-3xl font-bold text-gray-900 mb-2">{t("login.welcome")}</h2>
              <p className="text-gray-600">{t("login.subtitle")}</p>
            </div>

            {error && (
              <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg">
                <p className="text-sm text-red-700">{error}</p>
              </div>
            )}

            <form className="space-y-6" onSubmit={handleSubmit}>
              <div>
                <label className="block mb-2 text-sm font-semibold text-gray-700">
                  {t("login.email")}
                </label>
                <div className="relative">
                  <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
                    <FiMail className="text-gray-400" size={20} />
                  </div>
                  <input
                    type="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="seuemail@empresa.com"
                    className="w-full pl-12 pr-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition outline-none"
                    required
                  />
                </div>
              </div>

              <div>
                <label className="block mb-2 text-sm font-semibold text-gray-700">
                  {t("login.password")}
                </label>
                <div className="relative">
                  <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
                    <FiLock className="text-gray-400" size={20} />
                  </div>
                  <input
                    type="password"
                    value={senha}
                    onChange={(e) => setSenha(e.target.value)}
                    placeholder="••••••••"
                    className="w-full pl-12 pr-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition outline-none"
                    required
                  />
                </div>
              </div>

              <div className="flex items-center justify-between">
                <label className="flex items-center">
                  <input type="checkbox" className="rounded border-gray-300 text-indigo-600 focus:ring-indigo-500" />
                  <span className="ml-2 text-sm text-gray-600">{t("login.remember")}</span>
                </label>
                <Link to="/recuperar-senha" className="text-sm font-medium text-indigo-600 hover:text-indigo-700">
                  {t("login.forgot")}
                </Link>
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full flex items-center justify-center space-x-2 py-3 bg-gradient-to-r from-indigo-600 to-purple-600 text-white font-semibold rounded-lg hover:shadow-strong transition-all disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? (
                  <>
                    <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                    <span>{t("login.submitting")}</span>
                  </>
                ) : (
                  <>
                    <FiLogIn />
                    <span>{t("login.submit")}</span>
                  </>
                )}
              </button>
            </form>

            <div className="mt-6 text-center">
              <span className="text-sm text-gray-600">{t("login.noAccount")} </span>
              <Link to="/register" className="text-sm font-semibold text-indigo-600 hover:text-indigo-700">
                {t("login.register")}
              </Link>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
