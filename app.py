DESENVOLVEDOR = "Heitor Costa Silva"

import os
from datetime import timedelta

from flask import Flask
from flask_jwt_extended import JWTManager

from database import criar_tabelas
from routes import resposta_erro, resposta_sucesso
from routes.autores import autores_bp
from routes.livros import livros_bp
from routes.auth import auth_bp

app = Flask(__name__)

app.config["JWT_SECRET_KEY"] = os.environ.get(
    "JWT_SECRET_KEY", "chave-local-somente-para-o-exercicio-2026"
)
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=1)

jwt = JWTManager(app)

app.register_blueprint(autores_bp)
app.register_blueprint(livros_bp)
app.register_blueprint(auth_bp)


@jwt.unauthorized_loader
def token_ausente(motivo):
    return resposta_erro("Token ausente. Faça login.", 401)


@jwt.invalid_token_loader
def token_invalido(motivo):
    return resposta_erro("Token inválido", 401)


@jwt.expired_token_loader
def token_expirado(header, payload):
    return resposta_erro("Token expirado. Faça login novamente.", 401)


@app.errorhandler(400)
def requisicao_invalida(erro):
    return resposta_erro("Requisição inválida", 400)


@app.errorhandler(404)
def nao_encontrado(erro):
    return resposta_erro("Recurso não encontrado", 404)


@app.errorhandler(405)
def metodo_nao_permitido(erro):
    return resposta_erro("Método não permitido", 405)


@app.errorhandler(500)
def erro_interno(erro):
    return resposta_erro("Erro interno do servidor", 500)


@app.after_request
def adicionar_cabecalho(resposta):
    resposta.headers["X-API-Versao"] = "1.0"
    return resposta


@app.route("/", methods=["GET"])
def inicio():
    return resposta_sucesso("API Biblioteca", 200, versao="1.0")


criar_tabelas()

if __name__ == "__main__":
    app.run(debug=True)
