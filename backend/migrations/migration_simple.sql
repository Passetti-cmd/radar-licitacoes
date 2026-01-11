-- Script SQL SIMPLIFICADO para adicionar novas colunas
-- Execute este script no MySQL

USE radar_db;

-- Adicionar colunas na tabela users (ignora se já existir)
ALTER TABLE users 
ADD COLUMN IF NOT EXISTS role VARCHAR(50) DEFAULT 'user' AFTER password_hash;

ALTER TABLE users 
ADD COLUMN IF NOT EXISTS company_id INT NULL AFTER role;

ALTER TABLE users 
ADD COLUMN IF NOT EXISTS phone VARCHAR(20) NULL AFTER company_id;

ALTER TABLE users 
ADD COLUMN IF NOT EXISTS telegram_chat_id VARCHAR(100) NULL AFTER phone;

ALTER TABLE users 
ADD COLUMN IF NOT EXISTS cnae VARCHAR(20) NULL AFTER telegram_chat_id;

ALTER TABLE users 
ADD COLUMN IF NOT EXISTS is_active BOOLEAN DEFAULT TRUE AFTER cnae;

-- Criar tabela companies
CREATE TABLE IF NOT EXISTS companies (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    cnpj VARCHAR(18) NULL UNIQUE,
    cnae VARCHAR(20) NULL,
    description TEXT NULL,
    keywords_auto TEXT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_cnpj (cnpj)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Adicionar foreign key (se não existir)
-- Nota: MySQL não suporta IF NOT EXISTS para constraints, então execute manualmente se necessário
-- ALTER TABLE users ADD CONSTRAINT fk_users_company FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE SET NULL;

