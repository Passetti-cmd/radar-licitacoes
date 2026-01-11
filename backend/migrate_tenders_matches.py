import os
import pymysql
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME", "radar_db")
DB_PORT = int(os.getenv("DB_PORT", "3306"))

# Fallback to default values if not explicitly set in .env
DB_HOST = DB_HOST or "localhost"
DB_USER = DB_USER or "root"
DB_PASSWORD = DB_PASSWORD or ""
DB_NAME = DB_NAME or "radar_db"
DB_PORT = DB_PORT or 3306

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

    print("Executando migracao para adicionar colunas faltantes...")

    # Colunas da tabela tenders que podem estar faltando
    tenders_columns = [
        ("objeto", "TEXT NULL", "link"),
        ("orgao", "VARCHAR(500) NULL", "objeto"),
        ("modalidade", "VARCHAR(255) NULL", "orgao"),
        ("numero_processo", "VARCHAR(255) NULL", "modalidade"),
        ("valor_estimado", "VARCHAR(255) NULL", "numero_processo"),
        ("valor_estimado_numerico", "DECIMAL(15,2) NULL", "valor_estimado"),
        ("cidade", "VARCHAR(255) NULL", "valor_estimado_numerico"),
        ("estado", "VARCHAR(2) NULL", "cidade"),
        ("situacao", "VARCHAR(255) NULL", "estado"),
        ("id_pncp", "VARCHAR(255) NULL", "situacao"),
        ("id_externo", "VARCHAR(255) NULL", "id_pncp"),
        ("categoria", "VARCHAR(50) NULL", "id_externo"),
        ("data_sessao", "DATETIME NULL", "categoria"),
        ("date_posted", "DATE NULL", "data_sessao"),
        ("ultima_atualizacao", "DATETIME NULL", "date_posted"),
        ("origin", "VARCHAR(255) NULL", "ultima_atualizacao"),
        ("body", "TEXT NULL", "origin"),
        ("created_at", "DATETIME DEFAULT CURRENT_TIMESTAMP", "body"),
    ]

    for col_name, col_type, after_col in tenders_columns:
        try:
            # Verifica se a coluna já existe
            cursor.execute(f"""
                SELECT COUNT(*) FROM information_schema.COLUMNS 
                WHERE TABLE_SCHEMA = DATABASE() 
                AND TABLE_NAME = 'tenders' 
                AND COLUMN_NAME = '{col_name}'
            """)
            exists = cursor.fetchone()[0]
            
            if exists == 0:
                cursor.execute(f"""
                    ALTER TABLE tenders
                    ADD COLUMN {col_name} {col_type} AFTER {after_col}
                """)
                print(f"[OK] Coluna '{col_name}' adicionada à tabela tenders")
            else:
                print(f"[INFO] Coluna '{col_name}' já existe na tabela tenders")
        except Exception as e:
            if "Duplicate column name" in str(e) or "1060" in str(e):
                print(f"[INFO] Coluna '{col_name}' já existe na tabela tenders")
            else:
                print(f"[ERRO] Erro ao adicionar '{col_name}': {e}")

    # Adicionar índices se não existirem
    indexes = [
        ("idx_id_pncp", "id_pncp"),
        ("idx_id_externo", "id_externo"),
        ("idx_categoria", "categoria"),
    ]
    
    for idx_name, col_name in indexes:
        try:
            cursor.execute(f"""
                SELECT COUNT(*) FROM information_schema.STATISTICS 
                WHERE TABLE_SCHEMA = DATABASE() 
                AND TABLE_NAME = 'tenders' 
                AND INDEX_NAME = '{idx_name}'
            """)
            exists = cursor.fetchone()[0]
            
            if exists == 0:
                cursor.execute(f"""
                    CREATE INDEX {idx_name} ON tenders({col_name})
                """)
                print(f"[OK] Índice '{idx_name}' criado na tabela tenders")
            else:
                print(f"[INFO] Índice '{idx_name}' já existe na tabela tenders")
        except Exception as e:
            print(f"[INFO] Erro ao criar índice '{idx_name}': {e}")

    # Adicionar coluna 'created_at' na tabela matches (se não existir)
    try:
        cursor.execute("""
            SELECT COUNT(*) FROM information_schema.COLUMNS 
            WHERE TABLE_SCHEMA = DATABASE() 
            AND TABLE_NAME = 'matches' 
            AND COLUMN_NAME = 'created_at'
        """)
        exists = cursor.fetchone()[0]
        
        if exists == 0:
            cursor.execute("""
                ALTER TABLE matches
                ADD COLUMN created_at DATETIME DEFAULT CURRENT_TIMESTAMP AFTER notified
            """)
            print("[OK] Coluna 'created_at' adicionada à tabela matches")
        else:
            print("[INFO] Coluna 'created_at' já existe na tabela matches")
    except pymysql.err.OperationalError as e:
        if "Duplicate column name" in str(e) or "1060" in str(e):
            print("[INFO] Coluna 'created_at' já existe na tabela matches")
        else:
            raise

    conn.commit()
    print("\nMigracao concluida com sucesso!")
    print("Reinicie o servidor FastAPI agora")

    cursor.close()
    conn.close()

except Exception as e:
    print(f"ERRO FATAL: {e}")
    import traceback
    traceback.print_exc()
