
from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from .models import Cliente, Barbeiro, Servico, Agendamento


class TestesAPI(TestCase):

    def setUp(self):
        self.client_api = APIClient()

        self.cliente = Cliente.objects.create(
            nome="Carlos",
            telefone="98912345678"
        )

        self.barbeiro = Barbeiro.objects.create(
            nome="João",
            telefone="98987654321",
            comissao_percentual=Decimal("40.0")
        )

        self.servico = Servico.objects.create(
            nome="Corte",
            descricao="Corte tradicional",
            duracao_min=30,
            preco=Decimal("25.00")
        )

        self.data = timezone.now() + timedelta(days=10)

        self.agendamento = Agendamento.objects.create(
            cliente=self.cliente,
            barbeiro=self.barbeiro,
            servico=self.servico,
            data_hora=self.data,
            valor=Decimal("25.00")
        )

    def test_listar_entidades(self):
        for rota in [
            "/api/clientes/",
            "/api/barbeiros/",
            "/api/servicos/",
            "/api/agendamentos/"
        ]:
            resposta = self.client_api.get(rota)
            self.assertEqual(resposta.status_code, 200)

    def test_criar_agendamento(self):
        resposta = self.client_api.post(
            "/api/agendamentos/",
            {
                "cliente": self.cliente.id,
                "barbeiro": self.barbeiro.id,
                "servico": self.servico.id,
                "data_hora": (
                    self.data + timedelta(days=5)
                ).isoformat(),
                "valor": "25.00"
            },
            format="json"
        )

        self.assertEqual(resposta.status_code, 201)

    def test_id_inexistente_retorna_400(self):
        resposta = self.client_api.post(
            "/api/agendamentos/",
            {
                "cliente": 99999,
                "barbeiro": self.barbeiro.id,
                "servico": self.servico.id,
                "data_hora": (
                    self.data + timedelta(days=5)
                ).isoformat(),
                "valor": "25.00"
            },
            format="json"
        )

        self.assertEqual(resposta.status_code, 400)

    def test_data_passada_retorna_400(self):
        resposta = self.client_api.post(
            "/api/agendamentos/",
            {
                "cliente": self.cliente.id,
                "barbeiro": self.barbeiro.id,
                "servico": self.servico.id,
                "data_hora": (
                    timezone.now() - timedelta(days=1)
                ).isoformat(),
                "valor": "25.00"
            },
            format="json"
        )

        self.assertEqual(resposta.status_code, 400)

    def test_filtrar_por_cliente(self):
        resposta = self.client_api.get(
            f"/api/agendamentos/?cliente={self.cliente.id}"
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(len(resposta.data), 1)

    def test_proteger_registros_em_uso(self):
        urls = [
            f"/api/clientes/{self.cliente.id}/",
            f"/api/barbeiros/{self.barbeiro.id}/",
            f"/api/servicos/{self.servico.id}/"
        ]

        for url in urls:
            resposta = self.client_api.delete(url)
            self.assertEqual(resposta.status_code, 409)

    def test_marcar_falta(self):
        resposta = self.client_api.post(
            f"/api/agendamentos/{self.agendamento.id}/marcar_falta/"
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.data["status"], "faltou")

    def test_resumo(self):
        resposta = self.client_api.get(
            "/api/agendamentos/resumo/"
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.data["total"], 1)

    def test_conflito_de_horario(self):
        resposta = self.client_api.post(
            "/api/agendamentos/",
            {
                "cliente": self.cliente.id,
                "barbeiro": self.barbeiro.id,
                "servico": self.servico.id,
                "data_hora": self.data.isoformat(),
                "valor": "25.00"
            },
            format="json"
        )

        self.assertEqual(resposta.status_code, 409)
