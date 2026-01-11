import React from "react";
import { Link, useNavigate, useLocation } from "react-router-dom";
import {
  FiHome,
  FiKey,
  FiUser,
  FiLogOut,
  FiMenu,
  FiX,
  FiSearch,
  FiFilter,
} from "react-icons/fi";
import { useState } from "react";
import { useLanguage } from "../contexts/LanguageContext";
import LanguageSelector from "./LanguageSelector";

export default function Navbar() {
  const navigate = useNavigate();
  const location = useLocation();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const { t } = useLanguage();

  const handleLogout = () => {
    localStorage.removeItem("token");
    navigate("/");
  };

  const isActive = (path: string) => location.pathname === path;

  const navLinks = [
    { path: "/dashboard", label: t("nav.dashboard"), icon: FiHome },
    { path: "/filtros", label: t("nav.filters"), icon: FiFilter },
    { path: "/keywords", label: t("nav.keywords"), icon: FiKey },
    { path: "/profile", label: t("nav.profile"), icon: FiUser },
  ];

  return (
    <nav className="bg-white shadow-soft border-b border-gray-100 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          {/* Logo */}
          <Link to="/dashboard" className="flex items-center space-x-3 group">
            <div className="bg-gradient-to-br from-indigo-600 to-purple-600 p-2 rounded-lg group-hover:scale-110 transition-transform">
              <FiSearch className="text-white text-xl" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-gradient">
                {t("nav.brand")}
              </h1>
              <p className="text-xs text-gray-500 hidden sm:block">
                {t("nav.tagline")}
              </p>
            </div>
          </Link>

          {/* Desktop Navigation */}
          <div className="hidden md:flex items-center space-x-1">
            {navLinks.map(({ path, label, icon: Icon }) => (
              <Link
                key={path}
                to={path}
                className={`
                  flex items-center space-x-2 px-4 py-2 rounded-lg font-medium transition-all duration-200
                  ${
                    isActive(path)
                      ? "bg-indigo-50 text-indigo-700 shadow-sm"
                      : "text-gray-600 hover:bg-gray-50 hover:text-indigo-600"
                  }
                `}
              >
                <Icon className="text-lg" />
                <span>{label}</span>
              </Link>
            ))}
            <LanguageSelector />
            <button
              onClick={handleLogout}
              className="flex items-center space-x-2 px-4 py-2 rounded-lg font-medium text-red-600 hover:bg-red-50 transition-all duration-200 ml-2"
            >
              <FiLogOut className="text-lg" />
              <span>{t("nav.logout")}</span>
            </button>
          </div>

          {/* Mobile menu button */}
          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="md:hidden p-2 rounded-lg text-gray-600 hover:bg-gray-100 transition"
          >
            {mobileMenuOpen ? (
              <FiX className="text-2xl" />
            ) : (
              <FiMenu className="text-2xl" />
            )}
          </button>
        </div>
      </div>

      {/* Mobile Navigation */}
      {mobileMenuOpen && (
        <div className="md:hidden border-t border-gray-100 bg-white animate-fade-in">
          <div className="px-4 py-3 space-y-1">
            {navLinks.map(({ path, label, icon: Icon }) => (
              <Link
                key={path}
                to={path}
                onClick={() => setMobileMenuOpen(false)}
                className={`
                  flex items-center space-x-3 px-4 py-3 rounded-lg font-medium transition-all
                  ${
                    isActive(path)
                      ? "bg-indigo-50 text-indigo-700"
                      : "text-gray-600 hover:bg-gray-50"
                  }
                `}
              >
                <Icon className="text-xl" />
                <span>{label}</span>
              </Link>
            ))}
            <div className="px-4 py-2">
              <LanguageSelector />
            </div>
            <button
              onClick={() => {
                handleLogout();
                setMobileMenuOpen(false);
              }}
              className="flex items-center space-x-3 px-4 py-3 rounded-lg font-medium text-red-600 hover:bg-red-50 w-full text-left"
            >
              <FiLogOut className="text-xl" />
              <span>{t("nav.logout")}</span>
            </button>
          </div>
        </div>
      )}
    </nav>
  );
}
