import sqlite3
import hashlib
import os

DB_PATH = "usuarios.db"

def iniciar_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # 1. Garante que a tabela existe apenas com o campo chave inicial
    c.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            email TEXT PRIMARY KEY
        )
    """)
    
    # 2. Varre o banco para descobrir quais colunas já existem
    colunas_existentes = [col[1] for col in c.execute("PRAGMA table_info(usuarios)").fetchall()]
    
    # 3. Adiciona automaticamente as colunas necessárias para criptografia e dados
    if 'password_hash' not in colunas_existentes:
        c.execute("ALTER TABLE usuarios ADD COLUMN password_hash TEXT")
    if 'salt' not in colunas_existentes:
        c.execute("ALTER TABLE usuarios ADD COLUMN salt TEXT")
    if 'classe' not in colunas_existentes:
        c.execute("ALTER TABLE usuarios ADD COLUMN classe TEXT")
    if 'nome' not in colunas_existentes:
        c.execute("ALTER TABLE usuarios ADD COLUMN nome TEXT")
    if 'ativo' not in colunas_existentes:
        c.execute("ALTER TABLE usuarios ADD COLUMN ativo INTEGER DEFAULT 1")
        
    conn.commit()
    conn.close()

def gerar_hash(senha, salt=None):
    """Cria a criptografia SHA-256 da senha usando um salt exclusivo."""
    if salt is None:
        salt = os.urandom(16).hex()
    pw_hash = hashlib.sha256((senha + salt).encode('utf-8')).hexdigest()
    return pw_hash, salt

def listar_usuarios():
    """Retorna todos os emails cadastrados."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT email FROM usuarios")
    usuarios = [row[0] for row in c.fetchall()]
    conn.close()
    return usuarios

def cadastrar_usuario(nome, email, senha, classe):
    """Adiciona um novo usuário criptografando a senha com segurança."""
    email = email.lower().strip()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Verifica se é o primeiro usuário do sistema para torná-lo ADM
    c.execute("SELECT COUNT(*) FROM usuarios")
    if c.fetchone()[0] == 0:
        classe = "ADM"
        
    try:
        pw_hash, salt = gerar_hash(senha)
        c.execute("""
            INSERT INTO usuarios (email, password_hash, salt, classe, nome, ativo) 
            VALUES (?, ?, ?, ?, ?, 1)
        """, (email, pw_hash, salt, classe, nome))
        conn.commit()
        sucesso = True
    except sqlite3.IntegrityError:
        sucesso = False # Email já existe
    conn.close()
    return sucesso

def verificar_login(email_input, senha_input):
    """Verifica as credenciais descriptografando e comparando os hashes."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT email, password_hash, salt, classe, nome, ativo FROM usuarios WHERE email = ?", (email_input.lower().strip(),))
    resultado = c.fetchone()
    conn.close()

    if resultado:
        email, pw_hash_db, salt, classe, nome, ativo = resultado
        
        # Recria o hash com a senha digitada e o salt armazenado para comparar
        pw_hash_input, _ = gerar_hash(senha_input, salt)
        
        if pw_hash_input == pw_hash_db:
            return {
                "email": email,
                "classe": classe,
                "nome": nome if nome else "Usuário",
                "ativo": ativo
            }
    return None

def listar_usuarios_detalhes():
    """Retorna todos os usuários com dados estruturados para o painel web."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT email, classe, nome, ativo FROM usuarios")
    usuarios = [{"email": row[0], "classe": row[1], "nome": row[2], "ativo": row[3]} for row in c.fetchall()]
    conn.close()
    return usuarios

def atualizar_usuario_completo(email_antigo, novo_nome, novo_email, nova_classe, status_ativo):
    """Atualiza as informações cadastrais do perfil de usuário."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        UPDATE usuarios 
        SET nome = ?, email = ?, classe = ?, ativo = ? 
        WHERE email = ?
    """, (novo_nome, novo_email.lower().strip(), nova_classe, status_ativo, email_antigo.lower().strip()))
    conn.commit()
    conn.close()
    return True

def redefinir_senha_usuario(email, nova_senha):
    """Gera um novo hash de criptografia para a nova senha informada."""
    pw_hash, salt = gerar_hash(nova_senha)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE usuarios SET password_hash = ?, salt = ? WHERE email = ?", (pw_hash, salt, email.lower().strip()))
    conn.commit()
    conn.close()
    return True

def obter_classe_usuario(email):
    """Retorna o nível de acesso direto do banco de dados."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT classe FROM usuarios WHERE email=?", (email.lower().strip(),))
    resultado = c.fetchone()
    conn.close()
    return resultado[0] if resultado else "user"

def excluir_usuario(email):
    """Remove um usuário do banco de dados."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM usuarios WHERE email=?", (email.lower().strip(),))
    conn.commit()
    conn.close()
    return True