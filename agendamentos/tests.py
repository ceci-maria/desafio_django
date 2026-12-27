from datetime import datetime, timedelta

from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from .models import Agendamento


class AgendamentoAPITests(TestCase):
    endpoint = "/api/agendamentos/"

    def setUp(self):
        self.client = APIClient()

    def payload(self, **overrides):
        data = {
            "cliente_nome": "Maria Silva",
            "telefone": "9890000001",
            "servico": "corte",
            "data_hora": (timezone.now() + timedelta(days=2)).isoformat(),
            "valor": "35.00",
        }
        data.update(overrides)
        return data

    def criar_agendamento(self, **overrides):
        data = {
            "cliente_nome": "Cliente Teste",
            "telefone": "9890000001",
            "servico": "corte",
            "data_hora": timezone.now() + timedelta(days=2),
            "valor": "35.00",
        }
        data.update(overrides)
        return Agendamento.objects.create(**data)

    def test_crud_completo(self):
        response = self.client.post(self.endpoint, self.payload(), format="json")
        self.assertEqual(response.status_code, 201)
        agendamento_id = response.data["id"]
        self.assertEqual(response.data["status"], "agendado")

        response = self.client.get(self.endpoint)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["id"], agendamento_id)

        detalhe_url = f"{self.endpoint}{agendamento_id}/"
        response = self.client.get(detalhe_url)
        self.assertEqual(response.status_code, 200)

        response = self.client.put(
            detalhe_url,
            self.payload(
                cliente_nome="Maria Souza",
                telefone="9890000002",
                servico="barba",
                status="cancelado",
            ),
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["cliente_nome"], "Maria Souza")
        self.assertEqual(response.data["status"], "agendado")

        response = self.client.patch(
            detalhe_url,
            {"cliente_nome": "Maria Atualizada"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["cliente_nome"], "Maria Atualizada")

        response = self.client.delete(detalhe_url)
        self.assertEqual(response.status_code, 204)
        self.assertFalse(Agendamento.objects.filter(pk=agendamento_id).exists())

    def test_lista_paginada_com_dez_itens_por_pagina(self):
        for index in range(11):
            self.criar_agendamento(cliente_nome=f"Cliente {index:02}")

        response = self.client.get(self.endpoint)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 11)
        self.assertEqual(len(response.data["results"]), 10)
        self.assertIsNotNone(response.data["next"])
        self.assertIsNone(response.data["previous"])

    def test_data_hora_no_passado_e_recusada(self):
        passado = (timezone.now() - timedelta(days=1)).isoformat()

        response = self.client.post(
            self.endpoint,
            self.payload(data_hora=passado),
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("data_hora", response.data)

    def test_telefone_invalido_e_recusado(self):
        response = self.client.post(
            self.endpoint,
            self.payload(telefone="12345"),
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("telefone", response.data)

    def test_telefone_com_mascara_e_aceito_e_normalizado(self):
        response = self.client.post(
            self.endpoint,
            self.payload(telefone="(98) 98900-0001"),
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["telefone"], "98989000001")
        self.assertEqual(Agendamento.objects.get(pk=response.data["id"]).telefone, "98989000001")

    def test_valores_zero_e_negativo_sao_recusados(self):
        for valor in ("0", "-1.00"):
            with self.subTest(valor=valor):
                response = self.client.post(
                    self.endpoint,
                    self.payload(valor=valor),
                    format="json",
                )
                self.assertEqual(response.status_code, 400)
                self.assertIn("valor", response.data)

    def test_nome_curto_ou_apenas_numerico_e_recusado(self):
        for nome in ("A", "1"):
            with self.subTest(nome=nome):
                response = self.client.post(
                    self.endpoint,
                    self.payload(cliente_nome=nome),
                    format="json",
                )
                self.assertEqual(response.status_code, 400)
                self.assertIn("cliente_nome", response.data)

    def test_filtro_servico_aceita_maiusculas(self):
        corte = self.criar_agendamento(servico="corte")
        self.criar_agendamento(servico="barba", telefone="9890000002")

        response = self.client.get(self.endpoint, {"servico": "CORTE"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [item["id"] for item in response.data["results"]],
            [corte.id],
        )

    def test_filtro_data_valida(self):
        data_filtrada = datetime(2027, 1, 10, 12, tzinfo=timezone.get_current_timezone())
        correspondente = self.criar_agendamento(data_hora=data_filtrada)
        self.criar_agendamento(
            data_hora=datetime(2027, 1, 11, 12, tzinfo=timezone.get_current_timezone()),
            telefone="9890000002",
        )

        response = self.client.get(self.endpoint, {"data": "2027-01-10"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [item["id"] for item in response.data["results"]],
            [correspondente.id],
        )

    def test_filtro_data_invalida_retorna_400(self):
        mensagem = "Data inválida. Use o formato AAAA-MM-DD."
        for data in ("2026-02-30", "abc"):
            with self.subTest(data=data):
                response = self.client.get(self.endpoint, {"data": data})
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.data, {"detail": mensagem})

    def test_status_nao_pode_ser_definido_no_post_put_ou_patch(self):
        response = self.client.post(
            self.endpoint,
            self.payload(status="cancelado"),
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["status"], "agendado")

        detalhe_url = f"{self.endpoint}{response.data['id']}/"
        response = self.client.put(
            detalhe_url,
            self.payload(status="cancelado"),
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "agendado")

        response = self.client.patch(
            detalhe_url,
            {"status": "cancelado"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "agendado")

    def test_acoes_alteram_status_de_agendado(self):
        acoes = {
            "marcar_falta": "faltou",
            "concluir": "concluido",
            "cancelar": "cancelado",
        }
        for acao, status_final in acoes.items():
            with self.subTest(acao=acao):
                agendamento = self.criar_agendamento()
                response = self.client.post(
                    f"{self.endpoint}{agendamento.pk}/{acao}/",
                    {},
                    format="json",
                )
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.data["status"], status_final)
                agendamento.refresh_from_db()
                self.assertEqual(agendamento.status, status_final)

    def test_acoes_rejeitam_status_diferente_de_agendado_com_detail(self):
        acoes = ("marcar_falta", "concluir", "cancelar")
        outros_status = ("concluido", "faltou", "cancelado")
        for acao in acoes:
            for status_atual in outros_status:
                with self.subTest(acao=acao, status_atual=status_atual):
                    agendamento = self.criar_agendamento(status=status_atual)
                    response = self.client.post(
                        f"{self.endpoint}{agendamento.pk}/{acao}/",
                        {},
                        format="json",
                    )
                    self.assertEqual(response.status_code, 400)
                    self.assertIn("detail", response.data)
                    self.assertNotIn("erro", response.data)

    def test_resumo_retorna_contagens_de_status(self):
        for status_atual in ("agendado", "concluido", "faltou", "cancelado"):
            self.criar_agendamento(
                status=status_atual,
                telefone=f"98900000{len(status_atual):03}",
            )

        response = self.client.get("/api/agendamentos/resumo/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data,
            {
                "total": 4,
                "agendados": 1,
                "concluidos": 1,
                "faltou": 1,
                "cancelados": 1,
            },
        )

    def test_requisicao_invalida_retorna_400(self):
        response = self.client.post(
            self.endpoint,
            self.payload(telefone="inválido"),
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("telefone", response.data)

    def test_agendamento_inexistente_retorna_404(self):
        response = self.client.get(f"{self.endpoint}999999/")

        self.assertEqual(response.status_code, 404)
        self.assertIn("detail", response.data)

    def test_metodo_nao_permitido_retorna_405(self):
        response = self.client.post("/api/agendamentos/resumo/", {}, format="json")

        self.assertEqual(response.status_code, 405)
        self.assertIn("detail", response.data)
