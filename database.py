DESENVOLVEDOR = "Heitor Costa Silva"

import sqlite3
import os

CAMINHO_BANCO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "biblioteca.db")


def conectar_banco():
    conexao = sqlite3.connect(CAMINHO_BANCO)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao


def criar_tabelas():
    conexao = conectar_banco()

    try:
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS autores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                nacionalidade TEXT
            )
        """)

        conexao.execute("""
            CREATE TABLE IF NOT EXISTS livros (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                ano INTEGER,
                autor_id INTEGER NOT NULL,
                FOREIGN KEY (autor_id) REFERENCES autores(id)
            )
        """)

        conexao.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                senha TEXT NOT NULL,
                perfil TEXT NOT NULL DEFAULT 'usuario'
                    CHECK (perfil IN ('usuario', 'administrador'))
            )
        """)

        total = conexao.execute("SELECT COUNT(*) FROM autores").fetchone()[0]

        if total == 0:
            conexao.executemany(
                "INSERT INTO autores (nome, nacionalidade) VALUES (?, ?)",
                [
                    ("Machado de Assis", "Brasileira"),
                    ("Clarice Lispector", "Brasileira"),
                    ("José Saramago", "Portuguesa")
                ]
            )
            conexao.executemany(
                "INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?)",
                [
                    ("Dom Casmurro", 1899, 1),
                    ("A Hora da Estrela", 1977, 2),
                    ("Ensaio sobre a Cegueira", 1995, 3)
                ]
            )

        conexao.commit()

    except sqlite3.Error:
        conexao.rollback()
        raise

    finally:
        conexao.close()


if __name__ == "__main__":
    criar_tabelas()
    print("Banco de dados criado com sucesso")
