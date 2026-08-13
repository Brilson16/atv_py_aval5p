from database import db
from models.usuario import Usuario


class UsuarioRepository:
    def listar(self):
        return Usuario.query.order_by(Usuario.id).all()

    def buscar_por_id(self, usuario_id):
        return db.session.get(Usuario, usuario_id)

    def buscar_por_email(self, email):
        return Usuario.query.filter_by(email=email).first()

    def criar(self, usuario):
        db.session.add(usuario)
        db.session.commit()
        return usuario

    def atualizar(self, usuario, dados):
        for campo in ("nome", "email", "setor"):
            if campo in dados:
                setattr(usuario, campo, dados[campo])
        db.session.commit()
        return usuario

    def possui_chamados(self, usuario_id):
        from models.chamado import Chamado
        return Chamado.query.filter_by(usuario_id=usuario_id).first() is not None

    def excluir(self, usuario):
        db.session.delete(usuario)
        db.session.commit()
