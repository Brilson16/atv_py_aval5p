from datetime import datetime
from models.chamado import Chamado
from repositories.chamado_repository import ChamadoRepository
from repositories.usuario_repository import UsuarioRepository


class ChamadoRegraNegocioError(Exception):
    pass


class ChamadoService:
    PRIORIDADES = {"Baixa", "Média", "Alta"}
    STATUS_ABERTO = "Aberto"
    STATUS_ATENDIMENTO = "Em atendimento"
    STATUS_ENCERRADO = "Encerrado"

    def __init__(self):
        self.repository = ChamadoRepository()
        self.usuario_repository = UsuarioRepository()

    def listar(self):
        return self.repository.listar()

    def buscar(self, chamado_id):
        chamado = self.repository.buscar_por_id(chamado_id)
        if not chamado:
            raise ChamadoRegraNegocioError("Chamado não encontrado.")
        return chamado

    def listar_por_usuario(self, usuario_id):
        if not self.usuario_repository.buscar_por_id(usuario_id):
            raise ChamadoRegraNegocioError("Usuário não encontrado.")
        return self.repository.listar_por_usuario(usuario_id)

    def criar(self, dados):
        titulo = str(dados.get("titulo", "")).strip()
        descricao = str(dados.get("descricao", "")).strip()
        prioridade = str(dados.get("prioridade", "")).strip()
        usuario_id = dados.get("usuario_id")

        self._validar_titulo(titulo)
        self._validar_descricao(descricao)
        self._validar_prioridade(prioridade)

        usuario = self.usuario_repository.buscar_por_id(usuario_id)
        if not usuario:
            raise ChamadoRegraNegocioError("O usuário informado não existe.")

        if self.repository.contar_nao_encerrados_por_usuario(usuario_id) >= 5:
            raise ChamadoRegraNegocioError(
                "O usuário não pode possuir mais de cinco chamados não encerrados."
            )

        chamado = Chamado(
            titulo=titulo,
            descricao=descricao,
            prioridade=prioridade,
            status=self.STATUS_ABERTO,
            tecnico=str(dados.get("tecnico", "")).strip() or None,
            data_abertura=self._data_abertura(dados.get("data_abertura")),
            usuario_id=usuario_id,
        )
        return self.repository.criar(chamado)

    def atualizar(self, chamado_id, dados):
        chamado = self.buscar(chamado_id)

        if "titulo" in dados:
            titulo = str(dados["titulo"]).strip()
            self._validar_titulo(titulo)
            dados["titulo"] = titulo

        if "descricao" in dados:
            descricao = str(dados["descricao"]).strip()
            self._validar_descricao(descricao)
            dados["descricao"] = descricao

        if "prioridade" in dados:
            prioridade = str(dados["prioridade"]).strip()
            self._validar_prioridade(prioridade)
            dados["prioridade"] = prioridade

        if "usuario_id" in dados:
            usuario = self.usuario_repository.buscar_por_id(dados["usuario_id"])
            if not usuario:
                raise ChamadoRegraNegocioError("O usuário informado não existe.")

            if (
                dados["usuario_id"] != chamado.usuario_id
                and chamado.status != self.STATUS_ENCERRADO
                and self.repository.contar_nao_encerrados_por_usuario(
                    dados["usuario_id"]
                ) >= 5
            ):
                raise ChamadoRegraNegocioError(
                    "O usuário de destino já possui cinco chamados não encerrados."
                )

        if "status" in dados:
            raise ChamadoRegraNegocioError(
                "A alteração de status deve ser feita pelos endpoints de transição."
            )

        if "tecnico" in dados:
            dados["tecnico"] = str(dados["tecnico"]).strip() or None

        return self.repository.atualizar(chamado, dados)

    def excluir(self, chamado_id):
        chamado = self.buscar(chamado_id)
        self.repository.excluir(chamado)

    def iniciar(self, chamado_id):
        chamado = self.buscar(chamado_id)
        if chamado.status != self.STATUS_ABERTO:
            raise ChamadoRegraNegocioError(
                "Somente chamados com status 'Aberto' podem ser iniciados."
            )
        chamado.status = self.STATUS_ATENDIMENTO
        return self.repository.criar(chamado) if chamado.id is None else self._commit(chamado)

    def encerrar(self, chamado_id):
        chamado = self.buscar(chamado_id)
        if chamado.status != self.STATUS_ATENDIMENTO:
            raise ChamadoRegraNegocioError(
                "Somente chamados 'Em atendimento' podem ser encerrados."
            )
        chamado.status = self.STATUS_ENCERRADO
        return self._commit(chamado)

    def listar_abertos(self):
        return self.repository.listar_abertos()

    def listar_prioridade_alta(self):
        return self.repository.listar_prioridade_alta()

    def estatisticas(self):
        return self.repository.estatisticas()

    @staticmethod
    def _validar_titulo(titulo):
        if not titulo:
            raise ChamadoRegraNegocioError("Título é obrigatório.")
        if len(titulo) < 5:
            raise ChamadoRegraNegocioError(
                "O título deve possuir pelo menos 5 caracteres."
            )

    @staticmethod
    def _validar_descricao(descricao):
        if not descricao:
            raise ChamadoRegraNegocioError("Descrição é obrigatória.")
        if len(descricao) < 10:
            raise ChamadoRegraNegocioError(
                "A descrição deve possuir pelo menos 10 caracteres."
            )

    def _validar_prioridade(self, prioridade):
        if prioridade not in self.PRIORIDADES:
            raise ChamadoRegraNegocioError(
                "Prioridade inválida. Use Baixa, Média ou Alta."
            )

    @staticmethod
    def _data_abertura(valor):
        if not valor:
            return datetime.utcnow()
        try:
            return datetime.fromisoformat(str(valor).replace("Z", "+00:00")).replace(tzinfo=None)
        except ValueError:
            raise ChamadoRegraNegocioError(
                "data_abertura deve estar em formato ISO 8601 válido."
            )

    @staticmethod
    def _commit(chamado):
        from database import db
        db.session.commit()
        return chamado
