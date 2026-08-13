from models.usuario import Usuario
from repositories.usuario_repository import UsuarioRepository


class RegraNegocioError(Exception):
    pass


class UsuarioService:
    def __init__(self):
        self.repository = UsuarioRepository()

    def listar(self):
        return self.repository.listar()

    def buscar(self, usuario_id):
        usuario = self.repository.buscar_por_id(usuario_id)
        if not usuario:
            raise RegraNegocioError("Usuário não encontrado.")
        return usuario

    def criar(self, dados):
        nome = str(dados.get("nome", "")).strip()
        email = str(dados.get("email", "")).strip().lower()

        if not nome:
            raise RegraNegocioError("Nome é obrigatório.")
        if not email:
            raise RegraNegocioError("E-mail é obrigatório.")
        if self.repository.buscar_por_email(email):
            raise RegraNegocioError("Já existe um usuário com este e-mail.")

        usuario = Usuario(
            nome=nome,
            email=email,
            setor=str(dados.get("setor", "")).strip() or None
        )
        return self.repository.criar(usuario)

    def atualizar(self, usuario_id, dados):
        usuario = self.buscar(usuario_id)

        if "nome" in dados:
            nome = str(dados["nome"]).strip()
            if not nome:
                raise RegraNegocioError("Nome é obrigatório.")
            dados["nome"] = nome

        if "email" in dados:
            email = str(dados["email"]).strip().lower()
            if not email:
                raise RegraNegocioError("E-mail é obrigatório.")
            outro = self.repository.buscar_por_email(email)
            if outro and outro.id != usuario.id:
                raise RegraNegocioError("Já existe um usuário com este e-mail.")
            dados["email"] = email

        if "setor" in dados:
            dados["setor"] = str(dados["setor"]).strip() or None

        return self.repository.atualizar(usuario, dados)

    def excluir(self, usuario_id):
        usuario = self.buscar(usuario_id)
        if self.repository.possui_chamados(usuario_id):
            raise RegraNegocioError(
                "Não é permitido excluir um usuário que possui chamados cadastrados."
            )
        self.repository.excluir(usuario)
