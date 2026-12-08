DESENVOLVEDOR = "Heitor Costa Silva"

import sqlite3

from flask import Blueprint, request
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity

from database import conectar_banco
from routes import resposta_sucesso, resposta_erro, PERFIS_VALIDOS

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/cadastro", methods=["POST"])
def cadastrar_usuario():
    dados = request.get_json(silent=True)

    if not dados:
        return resposta_erro("Envie os dados em JSON", 400)

    nome = str(dados.get("nome") or "").strip()
    email = str(dados.get("email") or "").strip().lower()
    senha = str(dados.get("senha") or "")
    perfil = dados.get("perfil", "usuario")

    if not nome or not email or not senha:
        return resposta_erro("Nome, email e senha são obrigatórios", 400)

    if perfil not in PERFIS_VALIDOS:
        return resposta_erro("Perfil deve ser 'usuario' ou 'administrador'", 400)

    conexao = conectar_banco()

    try:
        existente = conexao.execute(
            "SELECT id FROM usuarios WHERE email = ?", (email,)
        ).fetchone()

        if existente:
            return resposta_erro("E-mail já cadastrado", 409)

        senha_hash = generate_password_hash(senha)

        cursor = conexao.execute(
            "INSERT INTO usuarios (nome, email, senha, perfil) VALUES (?, ?, ?, ?)",
            (nome, email, senha_hash, perfil)
        )
        conexao.commit()

        return resposta_sucesso(
            "Usuário cadastrado com sucesso", 201,
            dados={"id": cursor.lastrowid, "nome": nome, "email": email, "perfil": perfil}
        )

    except sqlite3.IntegrityError:
        conexao.rollback()
        return resposta_erro("E-mail já cadastrado", 409)

    except sqlite3.Error:
        conexao.rollback()
        return resposta_erro("Erro ao cadastrar usuário", 500)

    finally:
        conexao.close()


@auth_bp.route("/login", methods=["POST"])
def login():
    dados = request.get_json(silent=True)

    if not dados:
        return resposta_erro("Envie os dados em JSON", 400)

    email = str(dados.get("email") or "").strip().lower()
    senha = str(dados.get("senha") or "")

    if not email or not senha:
        return resposta_erro("Email e senha são obrigatórios", 400)

    conexao = conectar_banco()

    try:
        usuario = conexao.execute(
            "SELECT * FROM usuarios WHERE email = ?", (email,)
        ).fetchone()

    except sqlite3.Error:
        return resposta_erro("Erro ao realizar login", 500)

    finally:
        conexao.close()

    if usuario is None or not check_password_hash(usuario["senha"], senha):
        return resposta_erro("Email ou senha inválidos", 401)

    token = create_access_token(
        identity=str(usuario["id"]),
        additional_claims={"perfil": usuario["perfil"]}
    )

    return resposta_sucesso("Login realizado com sucesso", 200, token=token)


@auth_bp.route("/perfil", methods=["GET"])
@jwt_required()
def perfil():
    conexao = conectar_banco()

    try:
        usuario = conexao.execute(
            "SELECT id, nome, email, perfil FROM usuarios WHERE id = ?",
            (int(get_jwt_identity()),)
        ).fetchone()

        if usuario is None:
            return resposta_erro("Usuário não encontrado", 404)

        return resposta_sucesso("Perfil do usuário autenticado", 200, dados=dict(usuario))

    except sqlite3.Error:
        return resposta_erro("Erro ao consultar perfil", 500)

    finally:
        conexao.close()
