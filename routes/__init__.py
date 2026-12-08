DESENVOLVEDOR = "Heitor Costa Silva"

from functools import wraps

from flask import jsonify
from flask_jwt_extended import get_jwt, verify_jwt_in_request

PERFIS_VALIDOS = ("usuario", "administrador")


def resposta_sucesso(mensagem, status=200, **dados):
    corpo = {"erro": False, "mensagem": mensagem, "status": status}
    corpo.update(dados)
    return jsonify(corpo), status


def resposta_erro(mensagem, status):
    return jsonify({"erro": True, "mensagem": mensagem, "status": status}), status


def admin_required(funcao):
    @wraps(funcao)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        if get_jwt().get("perfil") != "administrador":
            return resposta_erro("Acesso negado: apenas administradores", 403)
        return funcao(*args, **kwargs)
    return wrapper
