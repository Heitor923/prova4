DESENVOLVEDOR = "Heitor Costa Silva"

import sqlite3

from flask import Blueprint, request

from database import conectar_banco
from routes import resposta_sucesso, resposta_erro, admin_required

livros_bp = Blueprint("livros", __name__)

CONSULTA_LIVROS = """
    SELECT
        livros.id,
        livros.titulo,
        livros.ano,
        autores.id AS autor_id,
        autores.nome AS autor_nome,
        autores.nacionalidade AS autor_nacionalidade
    FROM livros
    INNER JOIN autores ON livros.autor_id = autores.id
"""


def formatar_livro(linha):
    return {
        "id": linha["id"],
        "titulo": linha["titulo"],
        "ano": linha["ano"],
        "autor": {
            "id": linha["autor_id"],
            "nome": linha["autor_nome"],
            "nacionalidade": linha["autor_nacionalidade"]
        }
    }


def validar_livro(dados):
    if not dados:
        return None, None, None, "Envie os dados em JSON"

    titulo = str(dados.get("titulo") or "").strip()
    ano = dados.get("ano")
    autor_id = dados.get("autor_id")

    if not titulo:
        return None, None, None, "O campo 'titulo' é obrigatório"

    if not isinstance(autor_id, int) or isinstance(autor_id, bool):
        return None, None, None, "O campo 'autor_id' é obrigatório e deve ser um número inteiro"

    if ano is not None and (not isinstance(ano, int) or isinstance(ano, bool)):
        return None, None, None, "O campo 'ano' deve ser um número inteiro"

    return titulo, ano, autor_id, None


def buscar_livro_completo(conexao, id):
    linha = conexao.execute(CONSULTA_LIVROS + " WHERE livros.id = ?", (id,)).fetchone()
    return formatar_livro(linha) if linha else None


@livros_bp.route("/livros", methods=["GET"])
def listar_livros():
    conexao = conectar_banco()

    try:
        livros = conexao.execute(CONSULTA_LIVROS + " ORDER BY livros.id").fetchall()
        return resposta_sucesso("Livros encontrados", 200, dados=[formatar_livro(l) for l in livros])

    except sqlite3.Error:
        return resposta_erro("Erro ao consultar livros", 500)

    finally:
        conexao.close()


@livros_bp.route("/livros/<int:id>", methods=["GET"])
def buscar_livro(id):
    conexao = conectar_banco()

    try:
        livro = buscar_livro_completo(conexao, id)

        if livro is None:
            return resposta_erro("Livro não encontrado", 404)

        return resposta_sucesso("Livro encontrado", 200, dados=livro)

    except sqlite3.Error:
        return resposta_erro("Erro ao consultar livro", 500)

    finally:
        conexao.close()


@livros_bp.route("/livros", methods=["POST"])
@admin_required
def cadastrar_livro():
    titulo, ano, autor_id, erro = validar_livro(request.get_json(silent=True))

    if erro:
        return resposta_erro(erro, 400)

    conexao = conectar_banco()

    try:
        autor = conexao.execute("SELECT id FROM autores WHERE id = ?", (autor_id,)).fetchone()

        if autor is None:
            return resposta_erro("Autor não encontrado: o livro deve estar ligado a um autor existente", 404)

        cursor = conexao.execute(
            "INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?)",
            (titulo, ano, autor_id)
        )
        conexao.commit()

        return resposta_sucesso(
            "Livro cadastrado com sucesso", 201,
            dados=buscar_livro_completo(conexao, cursor.lastrowid)
        )

    except sqlite3.Error:
        conexao.rollback()
        return resposta_erro("Erro ao cadastrar livro", 500)

    finally:
        conexao.close()


@livros_bp.route("/livros/<int:id>", methods=["PUT"])
@admin_required
def atualizar_livro(id):
    titulo, ano, autor_id, erro = validar_livro(request.get_json(silent=True))

    if erro:
        return resposta_erro(erro, 400)

    conexao = conectar_banco()

    try:
        livro = conexao.execute("SELECT id FROM livros WHERE id = ?", (id,)).fetchone()

        if livro is None:
            return resposta_erro("Livro não encontrado", 404)

        autor = conexao.execute("SELECT id FROM autores WHERE id = ?", (autor_id,)).fetchone()

        if autor is None:
            return resposta_erro("Autor não encontrado: o livro deve estar ligado a um autor existente", 404)

        conexao.execute(
            "UPDATE livros SET titulo = ?, ano = ?, autor_id = ? WHERE id = ?",
            (titulo, ano, autor_id, id)
        )
        conexao.commit()

        return resposta_sucesso(
            "Livro atualizado com sucesso", 200,
            dados=buscar_livro_completo(conexao, id)
        )

    except sqlite3.Error:
        conexao.rollback()
        return resposta_erro("Erro ao atualizar livro", 500)

    finally:
        conexao.close()


@livros_bp.route("/livros/<int:id>", methods=["DELETE"])
@admin_required
def excluir_livro(id):
    conexao = conectar_banco()

    try:
        livro = conexao.execute("SELECT id FROM livros WHERE id = ?", (id,)).fetchone()

        if livro is None:
            return resposta_erro("Livro não encontrado", 404)

        conexao.execute("DELETE FROM livros WHERE id = ?", (id,))
        conexao.commit()

        return resposta_sucesso("Livro excluído com sucesso", 200)

    except sqlite3.Error:
        conexao.rollback()
        return resposta_erro("Erro ao excluir livro", 500)

    finally:
        conexao.close()
