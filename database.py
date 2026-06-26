import sqlite3
from pathlib import Path
from datetime import date

DB_PATH = Path(__file__).parent / "fazenda.db"


def conectar():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def executar(sql, params=()):
    with conectar() as conn:
        cur = conn.execute(sql, params)
        conn.commit()
        return cur.lastrowid


def consultar(sql, params=()):
    with conectar() as conn:
        return conn.execute(sql, params).fetchall()


def inicializar_banco():
    tabelas = [
        '''CREATE TABLE IF NOT EXISTS centros_custo (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL UNIQUE,
            tipo TEXT NOT NULL,
            ativo INTEGER DEFAULT 1
        )''',
        '''CREATE TABLE IF NOT EXISTS fornecedores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            telefone TEXT,
            email TEXT,
            documento TEXT,
            observacoes TEXT
        )''',
        '''CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            telefone TEXT,
            email TEXT,
            documento TEXT,
            observacoes TEXT
        )''',
        '''CREATE TABLE IF NOT EXISTS financeiro (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            tipo TEXT NOT NULL,
            descricao TEXT NOT NULL,
            categoria TEXT,
            centro_custo TEXT,
            valor REAL NOT NULL,
            vencimento TEXT,
            pagamento_recebimento TEXT,
            status TEXT DEFAULT 'Pendente',
            origem TEXT,
            observacoes TEXT
        )''',
        '''CREATE TABLE IF NOT EXISTS lotes_rebanho (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL UNIQUE,
            categoria TEXT NOT NULL,
            finalidade TEXT,
            potreiro TEXT,
            raca_predominante TEXT,
            quantidade INTEGER DEFAULT 0,
            peso_medio REAL DEFAULT 0,
            valor_medio_cabeca REAL DEFAULT 0,
            data_atualizacao TEXT,
            observacoes TEXT
        )''',
        '''CREATE TABLE IF NOT EXISTS movimentacoes_rebanho (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            lote TEXT NOT NULL,
            tipo TEXT NOT NULL,
            quantidade INTEGER NOT NULL,
            valor_total REAL DEFAULT 0,
            destino_origem TEXT,
            observacoes TEXT
        )''',
        '''CREATE TABLE IF NOT EXISTS sanidade_rebanho (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            lote TEXT NOT NULL,
            procedimento TEXT NOT NULL,
            produto TEXT,
            quantidade_cabecas INTEGER,
            custo_total REAL DEFAULT 0,
            proxima_data TEXT,
            responsavel TEXT,
            observacoes TEXT
        )''',
        '''CREATE TABLE IF NOT EXISTS pesagens_rebanho (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            lote TEXT NOT NULL,
            quantidade_pesada INTEGER,
            peso_medio REAL,
            observacoes TEXT
        )''',

        '''CREATE TABLE IF NOT EXISTS reproducao_rebanho (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            lote TEXT NOT NULL,
            tipo TEXT NOT NULL,
            matrizes_expostas INTEGER DEFAULT 0,
            matrizes_prenhes INTEGER DEFAULT 0,
            nascimentos INTEGER DEFAULT 0,
            perdas INTEGER DEFAULT 0,
            touro_ou_protocolo TEXT,
            custo_total REAL DEFAULT 0,
            observacoes TEXT
        )''',
        '''CREATE TABLE IF NOT EXISTS talhoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL UNIQUE,
            area_ha REAL NOT NULL,
            tipo_solo TEXT,
            sistema_irrigacao TEXT,
            observacoes TEXT
        )''',
        '''CREATE TABLE IF NOT EXISTS safras (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL UNIQUE,
            cultura TEXT DEFAULT 'Arroz',
            inicio TEXT,
            fim TEXT,
            status TEXT DEFAULT 'Planejada'
        )''',
        '''CREATE TABLE IF NOT EXISTS operacoes_arroz (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            safra TEXT NOT NULL,
            talhao TEXT NOT NULL,
            operacao TEXT NOT NULL,
            cultivar_produto TEXT,
            quantidade REAL DEFAULT 0,
            unidade TEXT,
            custo_total REAL DEFAULT 0,
            operador TEXT,
            maquina TEXT,
            observacoes TEXT
        )''',
        '''CREATE TABLE IF NOT EXISTS colheitas_arroz (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            safra TEXT NOT NULL,
            talhao TEXT NOT NULL,
            area_colhida_ha REAL,
            sacas REAL,
            umidade REAL,
            preco_medio REAL DEFAULT 0,
            destino TEXT,
            observacoes TEXT
        )''',
        '''CREATE TABLE IF NOT EXISTS maquinas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL UNIQUE,
            tipo TEXT,
            marca_modelo TEXT,
            ano INTEGER,
            horimetro_atual REAL DEFAULT 0,
            status TEXT DEFAULT 'Ativa',
            observacoes TEXT
        )''',
        '''CREATE TABLE IF NOT EXISTS manutencoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            maquina TEXT NOT NULL,
            tipo TEXT NOT NULL,
            horimetro REAL,
            descricao TEXT,
            custo REAL DEFAULT 0,
            proxima_manutencao TEXT,
            status TEXT DEFAULT 'Realizada'
        )''',
        '''CREATE TABLE IF NOT EXISTS estoque_itens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL UNIQUE,
            grupo TEXT NOT NULL,
            unidade TEXT NOT NULL,
            quantidade_atual REAL DEFAULT 0,
            estoque_minimo REAL DEFAULT 0,
            observacoes TEXT
        )''',
        '''CREATE TABLE IF NOT EXISTS estoque_movimentacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            item TEXT NOT NULL,
            tipo TEXT NOT NULL,
            quantidade REAL NOT NULL,
            custo_total REAL DEFAULT 0,
            destino_origem TEXT,
            observacoes TEXT
        )'''
    ]
    with conectar() as conn:
        for sql in tabelas:
            conn.execute(sql)
        conn.commit()

    centros = [
        ('Pecuária', 'Operacional'), ('Arroz', 'Operacional'), ('Máquinas', 'Operacional'),
        ('Combustível', 'Operacional'), ('Funcionários', 'Administrativo'), ('Veterinário', 'Operacional'),
        ('Medicamentos', 'Operacional'), ('Adubo', 'Operacional'), ('Sementes', 'Operacional'),
        ('Defensivos', 'Operacional'), ('Manutenção', 'Operacional'), ('Impostos', 'Administrativo'),
        ('Energia', 'Administrativo'), ('Diversos', 'Administrativo')
    ]
    for nome, tipo in centros:
        try:
            executar('INSERT INTO centros_custo (nome, tipo) VALUES (?, ?)', (nome, tipo))
        except sqlite3.IntegrityError:
            pass


def df(sql, params=()):
    import pandas as pd
    with conectar() as conn:
        return pd.read_sql_query(sql, conn, params=params)
