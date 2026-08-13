from flask import Blueprint, jsonify, request
from services.usuario_service import UsuarioService, RegraNegocioError

usuario_bp = Blueprint("usuarios", __name__)
service = UsuarioService()


@usuario_bp.get("/usuarios")
def listar_usuarios():
    return jsonify([u.to_dict() for u in service.listar()]), 200


@usuario_bp.post("/usuarios/")
def criar_usuario():
    try:
        dados = request.get_json(silent=True) or {}
        usuario = service.criar(dados)
        return jsonify(usuario.to_dict()), 201
    except RegraNegocioError as erro:
        return jsonify({"erro": str(erro)}), 400


@usuario_bp.put("/usuarios")
def atualizar_usuario():
    try:
        dados = request.get_json(silent=True) or {}
        usuario_id = dados.get("id")
        if usuario_id is None:
            return jsonify({"erro": "O campo id é obrigatório."}), 400
        usuario = service.atualizar(usuario_id, dados)
        return jsonify(usuario.to_dict()), 200
    except RegraNegocioError as erro:
        status = 404 if "não encontrado" in str(erro).lower() else 400
        return jsonify({"erro": str(erro)}), status


@usuario_bp.delete("/usuarios")
def excluir_usuario():
    try:
        dados = request.get_json(silent=True) or {}
        usuario_id = dados.get("id") or request.args.get("id", type=int)
        if usuario_id is None:
            return jsonify({"erro": "Informe o id do usuário no JSON ou na query string."}), 400
        service.excluir(usuario_id)
        return "", 204
    except RegraNegocioError as erro:
        status = 404 if "não encontrado" in str(erro).lower() else 409
        return jsonify({"erro": str(erro)}), status


@usuario_bp.get("/usuarios/Chamados")
def listar_todos_chamados_dos_usuarios():
    from repositories.chamado_repository import ChamadoRepository
    chamados = ChamadoRepository().listar()
    return jsonify([c.to_dict() for c in chamados]), 200


@usuario_bp.get("/usuarios/<int:usuario_id>/chamados")
def listar_chamados_usuario(usuario_id):
    try:
        chamados = service.repository.listar_por_usuario(usuario_id)
        if not service.repository.buscar_por_id(usuario_id):
            return jsonify({"erro": "Usuário não encontrado."}), 404
        return jsonify([c.to_dict() for c in chamados]), 200
    except RegraNegocioError as erro:
        return jsonify({"erro": str(erro)}), 404
