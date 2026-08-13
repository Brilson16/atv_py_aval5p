from database import db
from models.chamado import Chamado
from models.usuario import Usuario


class ChamadoRepository:
    def listar(self):
        return Chamado.query.order_by(Chamado.id).all()

    def buscar_por_id(self, chamado_id):
        return db.session.get(Chamado, chamado_id)

    def listar_por_usuario(self, usuario_id):
        return (
            Chamado.query
            .filter_by(usuario_id=usuario_id)
            .order_by(Chamado.id)
            .all()
        )

    def listar_abertos(self):
        return (
            Chamado.query
            .filter_by(status="Aberto")
            .order_by(Chamado.id)
            .all()
        )

    def listar_prioridade_alta(self):
        return (
            Chamado.query
            .filter_by(prioridade="Alta")
            .order_by(Chamado.id)
            .all()
        )

    def contar_nao_encerrados_por_usuario(self, usuario_id):
        return (
            Chamado.query
            .filter(
                Chamado.usuario_id == usuario_id,
                Chamado.status != "Encerrado"
            )
            .count()
        )

    def criar(self, chamado):
        db.session.add(chamado)
        db.session.commit()
        return chamado

    def atualizar(self, chamado, dados):
        for campo in ("titulo", "descricao", "prioridade", "tecnico", "usuario_id"):
            if campo in dados:
                setattr(chamado, campo, dados[campo])
        db.session.commit()
        return chamado

    def excluir(self, chamado):
        db.session.delete(chamado)
        db.session.commit()

    def estatisticas(self):
        return {
            "usuarios": db.session.query(db.func.count(Usuario.id)).scalar() or 0,
            "chamados": db.session.query(db.func.count(Chamado.id)).scalar() or 0,
            "abertos": Chamado.query.filter_by(status="Aberto").count(),
            "em_atendimento": Chamado.query.filter_by(status="Em atendimento").count(),
            "encerrados": Chamado.query.filter_by(status="Encerrado").count(),
        }
