"""
Script SIMPLES para executar a migração SQL
Execute: python migrate_simple.py
"""
import os
import pymysql
from dotenv import load_dotenv
from urllib.parse import urlparse

load_dotenv()

# Tenta usar variáveis individuais primeiro, depois DB_URL
DB_HOST = os.getenv("DB_HOST")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

# Se variáveis individuais não estiverem definidas, tenta DB_URL
if not (DB_HOST and DB_USER and DB_PASSWORD is not None):
    DB_URL = os.getenv("DB_URL")
    if DB_URL:
        # Parse da URL: mysql+pymysql://user:password@host:port/database
        from urllib.parse import unquote
        url = DB_URL.replace("mysql+pymysql://", "mysql://")
        parsed = urlparse(url)
        DB_USER = unquote(parsed.username or "root")
        DB_PASSWORD = unquote(parsed.password or "")
        DB_HOST = parsed.hostname or "localhost"
        DB_PORT = parsed.port or 3306
        DB_NAME = parsed.path.lstrip("/") or "radar_db"
    else:
        # Fallback para valores padrão
        DB_HOST = "localhost"
        DB_USER = "root"
        DB_PASSWORD = ""
        DB_NAME = "radar_db"
        DB_PORT = 3306
else:
    # Usa variáveis individuais
    DB_HOST = DB_HOST or "localhost"
    DB_USER = DB_USER or "root"
    DB_PASSWORD = DB_PASSWORD or ""
    DB_NAME = os.getenv("DB_NAME", "radar_db")
    DB_PORT = int(os.getenv("DB_PORT", "3306"))

try:
    conn = pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        charset='utf8mb4'
    )
    cursor = conn.cursor()
    
    print("Executando migracao...")
    
    # 1. Adicionar colunas à tabela users
    try:
        cursor.execute("""
            ALTER TABLE users 
            ADD COLUMN role VARCHAR(50) DEFAULT 'user' AFTER password_hash
        """)
        print("[OK] Coluna 'role' adicionada")
    except Exception as e:
        if "Duplicate column" in str(e):
            print("[INFO] Coluna 'role' ja existe")
        else:
            print(f"❌ Erro ao adicionar 'role': {e}")
    
    try:
        cursor.execute("""
            ALTER TABLE users 
            ADD COLUMN company_id INT NULL AFTER role
        """)
        print("[OK] Coluna 'company_id' adicionada")
    except Exception as e:
        if "Duplicate column" in str(e):
            print("[INFO] Coluna 'company_id' ja existe")
        else:
            print(f"[ERRO] Erro ao adicionar 'company_id': {e}")
    
    try:
        cursor.execute("""
            ALTER TABLE users 
            ADD COLUMN phone VARCHAR(20) NULL AFTER company_id
        """)
        print("[OK] Coluna 'phone' adicionada")
    except Exception as e:
        if "Duplicate column" in str(e):
            print("[INFO] Coluna 'phone' ja existe")
        else:
            print(f"[ERRO] Erro ao adicionar 'phone': {e}")
    
    try:
        cursor.execute("""
            ALTER TABLE users 
            ADD COLUMN telegram_chat_id VARCHAR(100) NULL AFTER phone
        """)
        print("[OK] Coluna 'telegram_chat_id' adicionada")
    except Exception as e:
        if "Duplicate column" in str(e):
            print("[INFO] Coluna 'telegram_chat_id' ja existe")
        else:
            print(f"[ERRO] Erro ao adicionar 'telegram_chat_id': {e}")
    
    try:
        cursor.execute("""
            ALTER TABLE users 
            ADD COLUMN cnae VARCHAR(20) NULL AFTER telegram_chat_id
        """)
        print("[OK] Coluna 'cnae' adicionada")
    except Exception as e:
        if "Duplicate column" in str(e):
            print("[INFO] Coluna 'cnae' ja existe")
        else:
            print(f"[ERRO] Erro ao adicionar 'cnae': {e}")
    
    try:
        cursor.execute("""
            ALTER TABLE users 
            ADD COLUMN is_active BOOLEAN DEFAULT TRUE AFTER cnae
        """)
        print("[OK] Coluna 'is_active' adicionada")
    except Exception as e:
        if "Duplicate column" in str(e):
            print("[INFO] Coluna 'is_active' ja existe")
        else:
            print(f"❌ Erro ao adicionar 'is_active': {e}")
    
    # 2. Criar tabela companies
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS companies (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                cnpj VARCHAR(18) NULL UNIQUE,
                cnae VARCHAR(20) NULL,
                description TEXT NULL,
                keywords_auto TEXT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        print("[OK] Tabela 'companies' criada/verificada")
    except Exception as e:
        print(f"[INFO] Erro ao criar tabela 'companies': {e}")
    
    # 3. Adicionar foreign key (se não existir)
    try:
        cursor.execute("""
            SELECT COUNT(*) FROM information_schema.table_constraints 
            WHERE constraint_schema = DATABASE() 
            AND table_name = 'users' 
            AND constraint_name = 'fk_users_company'
        """)
        exists = cursor.fetchone()[0]
        
        if exists == 0:
            cursor.execute("""
                ALTER TABLE users
                ADD CONSTRAINT fk_users_company
                FOREIGN KEY (company_id) REFERENCES companies(id)
                ON DELETE SET NULL
            """)
            print("[OK] Foreign key 'fk_users_company' adicionada")
        else:
            print("[INFO] Foreign key 'fk_users_company' ja existe")
    except Exception as e:
        print(f"[INFO] Erro ao adicionar foreign key: {e}")
    
    conn.commit()
    print("\n[OK] Migracao concluida com sucesso!")
    print("Reinicie o servidor FastAPI agora")
    
    cursor.close()
    conn.close()
    
except Exception as e:
    print(f"ERRO FATAL: {e}")
    import traceback
    traceback.print_exc()

