DESENVOLVEDOR = "Heitor Costa Silva"

import sqlite3

from flask import Blueprint, request

from database import conectar_banco
from routes import resposta_sucesso, resposta_erro, admin_required

autores_bp = Blueprint("autores", __name__)


def validar_autor(dados):
    if not dados:
        return None, None, "Envie os dados em JSON"

    nome = str(dados.get("nome") or "").strip()
    nacionalidade = str(dados.get("nacionalidade") or "").strip() or None

    if not nome:
        return None, None, "O campo 'nome' é obrigatório"

    return nome, nacionalidade, None


@autores_bp.route("/autores", methods=["GET"])
def listar_autores():
    conexao = conectar_banco()

    try:
        autores = conexao.execute("SELECT * FROM autores ORDER BY id").fetchall()
        return resposta_sucesso("Autores encontrados", 200, dados=[dict(a) for a in autores])

    except sqlite3.Error:
        return resposta_erro("Erro ao consultar autores", 500)

    finally:
        conexao.close()


@autores_bp.route("/autores/<int:id>", methods=["GET"])
def buscar_autor(id):
    conexao = conectar_banco()

    try:
        autor = conexao.execute("SELECT * FROM autores WHERE id = ?", (id,)).fetchone()

        if autor is None:
            return resposta_erro("Autor não encontrado", 404)

        return resposta_sucesso("Autor encontrado", 200, dados=dict(autor))

    except sqlite3.Error:
        return resposta_erro("Erro ao consultar autor", 500)

    finally:
        conexao.close()


@autores_bp.route("/autores", methods=["POST"])
@admin_required
def cadastrar_autor():
    nome, nacionalidade, erro = validar_autor(request.get_json(silent=True))

    if erro:
        return resposta_erro(erro, 400)

    conexao = conectar_banco()

    try:
        cursor = conexao.execute(
            "INSERT INTO autores (nome, nacionalidade) VALUES (?, ?)",
            (nome, nacionalidade)
        )
        conexao.commit()

        return resposta_sucesso(
            "Autor cadastrado com sucesso", 201,
            dados={"id": cursor.lastrowid, "nome": nome, "nacionalidade": nacionalidade}
        )

    except sqlite3.Error:
        conexao.rollback()
        return resposta_erro("Erro ao cadastrar autor", 500)

    finally:
        conexao.close()


@autores_bp.route("/autores/<int:id>", methods=["PUT"])
@admin_required
def atualizar_autor(id):
    nome, nacionalidade, erro = validar_autor(request.get_json(silent=True))

    if erro:
        return resposta_erro(erro, 400)

    conexao = conectar_banco()

    try:
        autor = conexao.execute("SELECT id FROM autores WHERE id = ?", (id,)).fetchone()

        if autor is None:
            return resposta_erro("Autor não encontrado", 404)

        conexao.execute(
            "UPDATE autores SET nome = ?, nacionalidade = ? WHERE id = ?",
            (nome, nacionalidade, id)
        )
        conexao.commit()

        return resposta_sucesso(
            "Autor atualizado com sucesso", 200,
            dados={"id": id, "nome": nome, "nacionalidade": nacionalidade}
        )

    except sqlite3.Error:
        conexao.rollback()
        return resposta_erro("Erro ao atualizar autor", 500)

    finally:
        conexao.close()


@autores_bp.route("/autores/<int:id>", methods=["DELETE"])
@admin_required
def excluir_autor(id):
    conexao = conectar_banco()

    try:
        autor = conexao.execute("SELECT id FROM autores WHERE id = ?", (id,)).fetchone()

        if autor is None:
            return resposta_erro("Autor não encontrado", 404)

        livro = conexao.execute("SELECT id FROM livros WHERE autor_id = ?", (id,)).fetchone()

        if livro:
            return resposta_erro("Autor possui livros cadastrados, exclua os livros primeiro", 409)

        conexao.execute("DELETE FROM autores WHERE id = ?", (id,))
        conexao.commit()

        return resposta_sucesso("Autor excluído com sucesso", 200)

    except sqlite3.Error:
        conexao.rollback()
        return resposta_erro("Erro ao excluir autor", 500)

    finally:
        conexao.close()
