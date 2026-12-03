from datetime import timedelta
from decimal import Decimal

from django.contrib.admin.sites import AdminSite
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from .admin import AgendamentoAdmin
from .models import Agendamento


def futura_data(dias: int = 10, horas: int = 0):
    return (timezone.now() + timedelta(days=dias, hours=horas)).replace(
        microsecond=0
    )


class AgendamentoModelAdminTest(TestCase):
    def test_str_retorna_cliente_e_servico(self):
        agendamento = Agendamento.objects.create(
            cliente_nome="Carlos Silva",
            telefone="98990000001",
            servico="corte",
            data_hora=futura_data(5),
            valor=Decimal("35.00"),
        )
        self.assertEqual(str(agendamento), "Carlos Silva - corte")

    def test_ordenacao_padrao_por_data_hora(self):
        tarde = Agendamento.objects.create(
            cliente_nome="Bruno",
            telefone="98990000002",
            servico="barba",
            data_hora=futura_data(10),
            valor=Decimal("25.00"),
        )
        cedo = Agendamento.objects.create(
            cliente_nome="André",
            telefone="98990000003",
            servico="corte",
            data_hora=futura_data(2),
            valor=Decimal("35.00"),
        )
        self.assertEqual(list(Agendamento.objects.all()), [cedo, tarde])

    def test_admin_formatacao_telefone_e_valor(self):
        model_admin = AgendamentoAdmin(Agendamento, AdminSite())
        agendamento_celular = Agendamento(
            cliente_nome="Lucas",
            telefone="98991234567",
            servico="combo",
            data_hora=futura_data(3),
            valor=Decimal("60.00"),
        )
        agendamento_fixo = Agendamento(
            cliente_nome="Pedro",
            telefone="9832123456",
            servico="corte",
            data_hora=futura_data(4),
            valor=Decimal("30.50"),
        )
        self.assertEqual(
            model_admin.telefone_formatado(agendamento_celular),
            "(98) 99123-4567",
        )
        self.assertEqual(
            model_admin.telefone_formatado(agendamento_fixo),
            "(98) 3212-3456",
        )
        self.assertEqual(
            model_admin.valor_formatado(agendamento_fixo),
            "R$ 30,50",
        )


class AgendamentoCRUDTest(APITestCase):
    def setUp(self):
        self.list_url = reverse("agendamento-list")
        self.agendamento = Agendamento.objects.create(
            cliente_nome="Carlos",
            telefone="98990000001",
            servico="corte",
            data_hora=futura_data(15),
            valor=Decimal("30.00"),
        )
        self.detail_url = reverse(
            "agendamento-detail", kwargs={"pk": self.agendamento.pk}
        )

    def test_listar_agendamentos_200(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["cliente_nome"], "Carlos")

    def test_criar_agendamento_201(self):
        payload = {
            "cliente_nome": "Rafael Souza",
            "telefone": "98991234567",
            "servico": "combo",
            "data_hora": futura_data(20).isoformat(),
            "valor": "65.00",
        }
        response = self.client.post(self.list_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], "agendado")
        self.assertEqual(Agendamento.objects.count(), 2)

    def test_criar_agendamento_normaliza_telefone_com_mascara(self):
        payload = {
            "cliente_nome": "João Pedro",
            "telefone": "(98) 99888-7766",
            "servico": "barba",
            "data_hora": futura_data(25).isoformat(),
            "valor": "28.00",
        }
        response = self.client.post(self.list_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["telefone"], "98998887766")

    def test_consultar_agendamento_por_id_200(self):
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], self.agendamento.id)

    def test_consultar_agendamento_inexistente_404(self):
        url = reverse("agendamento-detail", kwargs={"pk": 99999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_atualizar_agendamento_put_200(self):
        payload = {
            "cliente_nome": "Carlos Eduardo",
            "telefone": "98990000099",
            "servico": "combo",
            "data_hora": futura_data(30).isoformat(),
            "valor": "70.00",
            "status": "concluido",
        }
        response = self.client.put(self.detail_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.agendamento.refresh_from_db()
        self.assertEqual(self.agendamento.servico, "combo")
        self.assertEqual(self.agendamento.status, "concluido")

    def test_atualizar_agendamento_patch_200(self):
        response = self.client.patch(
            self.detail_url, {"valor": "50.00"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.agendamento.refresh_from_db()
        self.assertEqual(self.agendamento.valor, Decimal("50.00"))

    def test_excluir_agendamento_204(self):
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(
            Agendamento.objects.filter(pk=self.agendamento.pk).exists()
        )

    def test_metodo_nao_permitido_405(self):
        response = self.client.delete(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)


class AgendamentoValidacaoTest(APITestCase):
    def setUp(self):
        self.list_url = reverse("agendamento-list")
        self.payload_valido = {
            "cliente_nome": "Marcos",
            "telefone": "98990000010",
            "servico": "corte",
            "data_hora": futura_data(12).isoformat(),
            "valor": "40.00",
        }

    def test_rejeita_telefone_invalido_400(self):
        payload = {**self.payload_valido, "telefone": "12345"}
        response = self.client.post(self.list_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("telefone", response.data)

    def test_rejeita_data_no_passado_400(self):
        passado = (timezone.now() - timedelta(days=1)).isoformat()
        payload = {**self.payload_valido, "data_hora": passado}
        response = self.client.post(self.list_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("data_hora", response.data)

    def test_rejeita_reagendamento_para_passado_no_patch_400(self):
        agendamento = Agendamento.objects.create(
            cliente_nome="Felipe",
            telefone="98990000011",
            servico="corte",
            data_hora=futura_data(10),
            valor=Decimal("35.00"),
        )
        detail_url = reverse("agendamento-detail", kwargs={"pk": agendamento.pk})
        passado = (timezone.now() - timedelta(hours=2)).isoformat()
        response = self.client.patch(
            detail_url, {"data_hora": passado}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("data_hora", response.data)

    def test_rejeita_valor_zero_ou_negativo_400(self):
        for valor_invalido in ("0.00", "-15.00"):
            payload = {**self.payload_valido, "valor": valor_invalido}
            response = self.client.post(self.list_url, payload, format="json")
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            self.assertIn("valor", response.data)

    def test_rejeita_cliente_nome_vazio_400(self):
        payload = {**self.payload_valido, "cliente_nome": "   "}
        response = self.client.post(self.list_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("cliente_nome", response.data)

    def test_rejeita_servico_inexistente_400(self):
        payload = {**self.payload_valido, "servico": "tintura"}
        response = self.client.post(self.list_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("servico", response.data)


class AgendamentoFiltrosTest(APITestCase):
    def setUp(self):
        self.list_url = reverse("agendamento-list")
        self.data_alvo = futura_data(10)
        self.outra_data = futura_data(20)

        self.a1 = Agendamento.objects.create(
            cliente_nome="Carlos Alberto",
            telefone="98991111111",
            servico="corte",
            data_hora=self.data_alvo,
            valor=Decimal("30.00"),
            status="agendado",
        )
        self.a2 = Agendamento.objects.create(
            cliente_nome="Diego Martins",
            telefone="98992222222",
            servico="combo",
            data_hora=self.outra_data,
            valor=Decimal("65.00"),
            status="concluido",
        )

    def test_filtrar_por_servico(self):
        response = self.client.get(self.list_url, {"servico": "corte"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([item["id"] for item in response.data], [self.a1.id])

    def test_filtrar_por_status(self):
        response = self.client.get(self.list_url, {"status": "concluido"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([item["id"] for item in response.data], [self.a2.id])

    def test_filtrar_por_data_valida(self):
        data_local = timezone.localtime(self.data_alvo).date().isoformat()
        response = self.client.get(self.list_url, {"data": data_local})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([item["id"] for item in response.data], [self.a1.id])

    def test_filtrar_por_data_invalida_retorna_400(self):
        response = self.client.get(self.list_url, {"data": "10-01-2027"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("data", response.data)

    def test_busca_textual_search(self):
        response = self.client.get(self.list_url, {"search": "Diego"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([item["id"] for item in response.data], [self.a2.id])

    def test_ordenacao_por_valor_decrescente(self):
        response = self.client.get(self.list_url, {"ordering": "-valor"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            [item["id"] for item in response.data], [self.a2.id, self.a1.id]
        )


class AgendamentoAcoesEResumoTest(APITestCase):
    def setUp(self):
        self.resumo_url = reverse("agendamento-resumo")

    def test_marcar_falta_em_agendado_200(self):
        agendamento = Agendamento.objects.create(
            cliente_nome="Gabriel",
            telefone="98993333333",
            servico="barba",
            data_hora=futura_data(5),
            valor=Decimal("25.00"),
            status="agendado",
        )
        url = reverse("agendamento-marcar-falta", kwargs={"pk": agendamento.pk})
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "faltou")

        agendamento.refresh_from_db()
        self.assertEqual(agendamento.status, "faltou")

    def test_marcar_falta_em_status_invalido_400(self):
        for status_inicial in ("concluido", "faltou", "cancelado"):
            agendamento = Agendamento.objects.create(
                cliente_nome="Henrique",
                telefone="98994444444",
                servico="corte",
                data_hora=futura_data(6),
                valor=Decimal("35.00"),
                status=status_inicial,
            )
            url = reverse(
                "agendamento-marcar-falta", kwargs={"pk": agendamento.pk}
            )
            response = self.client.post(url)
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            self.assertEqual(response.data["status_atual"], status_inicial)

    def test_resumo_executa_apenas_uma_query_e_conta_todos_status(self):
        Agendamento.objects.create(
            cliente_nome="A",
            telefone="98990000001",
            servico="corte",
            data_hora=futura_data(1),
            valor=Decimal("30.00"),
            status="agendado",
        )
        Agendamento.objects.create(
            cliente_nome="B",
            telefone="98990000002",
            servico="barba",
            data_hora=futura_data(2),
            valor=Decimal("25.00"),
            status="agendado",
        )
        Agendamento.objects.create(
            cliente_nome="C",
            telefone="98990000003",
            servico="combo",
            data_hora=futura_data(3),
            valor=Decimal("60.00"),
            status="concluido",
        )
        Agendamento.objects.create(
            cliente_nome="D",
            telefone="98990000004",
            servico="corte",
            data_hora=futura_data(4),
            valor=Decimal("30.00"),
            status="faltou",
        )
        Agendamento.objects.create(
            cliente_nome="E",
            telefone="98990000005",
            servico="barba",
            data_hora=futura_data(5),
            valor=Decimal("25.00"),
            status="cancelado",
        )

        with self.assertNumQueries(1):
            response = self.client.get(self.resumo_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data,
            {
                "total": 5,
                "agendados": 2,
                "concluidos": 1,
                "faltou": 1,
                "cancelados": 1,
            },
        )
