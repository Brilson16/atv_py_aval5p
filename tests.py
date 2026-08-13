from app import app
from database import db
from models.usuario import Usuario
from models.chamado import Chamado


def reset_database():
    with app.app_context():
        db.drop_all()
        db.create_all()


def run_tests():
    reset_database()
    client = app.test_client()

    response = client.post(
        "/usuarios/",
        json={
            "nome": "João Silva",
            "email": "joao@empresa.com",
            "setor": "TI"
        }
    )
    assert response.status_code == 201
    usuario_id = response.get_json()["id"]

    response = client.post(
        "/chamados/",
        json={
            "titulo": "Computador sem rede",
            "descricao": "O computador está sem acesso à rede interna.",
            "prioridade": "Alta",
            "usuario_id": usuario_id
        }
    )
    assert response.status_code == 201
    chamado_id = response.get_json()["id"]
    assert response.get_json()["status"] == "Aberto"

    response = client.patch(f"/chamados/{chamado_id}/encerrar")
    assert response.status_code == 409

    response = client.patch(f"/chamados/{chamado_id}/iniciar")
    assert response.status_code == 200
    assert response.get_json()["status"] == "Em atendimento"

    response = client.patch(f"/chamados/{chamado_id}/encerrar")
    assert response.status_code == 200
    assert response.get_json()["status"] == "Encerrado"

    response = client.patch(f"/chamados/{chamado_id}/iniciar")
    assert response.status_code == 409

    response = client.post(
        "/usuarios/",
        json={
            "nome": "Outro Usuário",
            "email": "joao@empresa.com",
            "setor": "RH"
        }
    )
    assert response.status_code == 400

    response = client.delete("/usuarios", json={"id": usuario_id})
    assert response.status_code == 409

    response = client.get("/estatisticas")
    assert response.status_code == 200
    assert response.get_json()["usuarios"] == 1
    assert response.get_json()["chamados"] == 1
    assert response.get_json()["encerrados"] == 1

    print("Todos os testes passaram.")


if __name__ == "__main__":
    run_tests()
