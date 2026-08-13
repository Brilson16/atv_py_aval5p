from flask import Blueprint, jsonify, request
from services.chamado_service import ChamadoService, ChamadoRegraNegocioError

chamado_bp = Blueprint("chamados", __name__)
service = ChamadoService()


@chamado_bp.get("/chamados")
def listar_chamados():
    return jsonify([c.to_dict() for c in service.listar()]), 200


@chamado_bp.post("/chamados/")
def criar_chamado():
    try:
        dados = request.get_json(silent=True) or {}
        chamado = service.criar(dados)
        return jsonify(chamado.to_dict()), 201
    except ChamadoRegraNegocioError as erro:
        return jsonify({"erro": str(erro)}), 400


@chamado_bp.put("/chamados")
def atualizar_chamado():
    try:
        dados = request.get_json(silent=True) or {}
        chamado_id = dados.get("id")
        if chamado_id is None:
            return jsonify({"erro": "O campo id é obrigatório."}), 400
        chamado = service.atualizar(chamado_id, dados)
        return jsonify(chamado.to_dict()), 200
    except ChamadoRegraNegocioError as erro:
        status = 404 if "não encontrado" in str(erro).lower() else 400
        return jsonify({"erro": str(erro)}), status


@chamado_bp.delete("/chamados")
def excluir_chamado():
    try:
        dados = request.get_json(silent=True) or {}
        chamado_id = dados.get("id") or request.args.get("id", type=int)
        if chamado_id is None:
            return jsonify({"erro": "Informe o id do chamado no JSON ou na query string."}), 400
        service.excluir(chamado_id)
        return "", 204
    except ChamadoRegraNegocioError as erro:
        status = 404 if "não encontrado" in str(erro).lower() else 400
        return jsonify({"erro": str(erro)}), status


@chamado_bp.patch("/chamados/<int:chamado_id>/iniciar")
def iniciar_chamado(chamado_id):
    try:
        chamado = service.iniciar(chamado_id)
        return jsonify(chamado.to_dict()), 200
    except ChamadoRegraNegocioError as erro:
        status = 404 if "não encontrado" in str(erro).lower() else 409
        return jsonify({"erro": str(erro)}), status


@chamado_bp.patch("/chamados/<int:chamado_id>/encerrar")
def encerrar_chamado(chamado_id):
    try:
        chamado = service.encerrar(chamado_id)
        return jsonify(chamado.to_dict()), 200
    except ChamadoRegraNegocioError as erro:
        status = 404 if "não encontrado" in str(erro).lower() else 409
        return jsonify({"erro": str(erro)}), status


@chamado_bp.get("/chamados/abertos")
def chamados_abertos():
    return jsonify([c.to_dict() for c in service.listar_abertos()]), 200


@chamado_bp.get("/chamados/prioridade/alta")
def chamados_prioridade_alta():
    return jsonify([c.to_dict() for c in service.listar_prioridade_alta()]), 200


@chamado_bp.get("/estatisticas")
def estatisticas():
    return jsonify(service.estatisticas()), 200
