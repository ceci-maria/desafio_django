
from django.db.models.deletion import ProtectedError
from django.utils.dateparse import parse_date
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .models import Agendamento, Barbeiro, Cliente, Servico
from .serializers import (
    AgendamentoSerializer,
    BarbeiroSerializer,
    ClienteSerializer,
    ServicoSerializer,
)


class RegistroProtegidoViewSet(viewsets.ModelViewSet):
    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {
                    "erro": "Este registro está sendo utilizado em um agendamento."
                },
                status=status.HTTP_409_CONFLICT,
            )


class ClienteViewSet(RegistroProtegidoViewSet):
    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer


class BarbeiroViewSet(RegistroProtegidoViewSet):
    queryset = Barbeiro.objects.all()
    serializer_class = BarbeiroSerializer


class ServicoViewSet(RegistroProtegidoViewSet):
    queryset = Servico.objects.all()
    serializer_class = ServicoSerializer


class AgendamentoViewSet(viewsets.ModelViewSet):
    serializer_class = AgendamentoSerializer

    def get_queryset(self):
        queryset = Agendamento.objects.select_related(
            "cliente", "barbeiro", "servico"
        ).all()

        cliente_id = self.request.query_params.get("cliente")
        barbeiro_id = self.request.query_params.get("barbeiro")
        servico_id = self.request.query_params.get("servico")
        data_str = self.request.query_params.get("data")

        if cliente_id:
            queryset = queryset.filter(cliente_id=cliente_id)

        if barbeiro_id:
            queryset = queryset.filter(barbeiro_id=barbeiro_id)

        if servico_id:
            queryset = queryset.filter(servico_id=servico_id)

        if data_str:
            data_filtrada = parse_date(data_str)
            if data_filtrada:
                queryset = queryset.filter(data_hora__date=data_filtrada)

        return queryset

    def _verificar_conflito_409(self, barbeiro, data_hora, instance=None):
        if barbeiro and not barbeiro.ativo:
            return Response(
                {"erro": "Não é possível agendar com um barbeiro inativo."},
                status=status.HTTP_409_CONFLICT,
            )

        if barbeiro and data_hora:
            conflitos = Agendamento.objects.filter(
                barbeiro=barbeiro,
                data_hora=data_hora,
            ).exclude(status__in=["cancelado", "faltou"])

            if instance is not None:
                conflitos = conflitos.exclude(pk=instance.pk)

            if conflitos.exists():
                return Response(
                    {
                        "erro": "Conflito de horário: este barbeiro já possui agendamento neste horário."
                    },
                    status=status.HTTP_409_CONFLICT,
                )

        return None

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)

        try:
            serializer.is_valid(raise_exception=True)
        except ValidationError as exc:
            return Response(
                exc.detail,
                status=status.HTTP_400_BAD_REQUEST
            )

        resposta_conflito = self._verificar_conflito_409(
            barbeiro=serializer.validated_data.get("barbeiro"),
            data_hora=serializer.validated_data.get("data_hora"),
        )

        if resposta_conflito is not None:
            return resposta_conflito

        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
            headers=headers
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()

        serializer = self.get_serializer(
            instance,
            data=request.data,
            partial=partial
        )

        try:
            serializer.is_valid(raise_exception=True)
        except ValidationError as exc:
            return Response(
                exc.detail,
                status=status.HTTP_400_BAD_REQUEST
            )

        barbeiro = serializer.validated_data.get(
            "barbeiro", instance.barbeiro
        )
        data_hora = serializer.validated_data.get(
            "data_hora", instance.data_hora
        )

        resposta_conflito = self._verificar_conflito_409(
            barbeiro=barbeiro,
            data_hora=data_hora,
            instance=instance,
        )

        if resposta_conflito is not None:
            return resposta_conflito

        self.perform_update(serializer)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=["post"], url_path="marcar_falta")
    def marcar_falta(self, request, pk=None):
        agendamento = self.get_object()

        if agendamento.status != "agendado":
            return Response(
                {
                    "erro": "Só é possível marcar falta para agendamentos com status 'agendado'.",
                    "status_atual": agendamento.status,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        agendamento.status = "faltou"
        agendamento.save(update_fields=["status"])

        serializer = self.get_serializer(agendamento)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )


@api_view(["GET"])
def resumo(request):
    return Response({
        "total": Agendamento.objects.count(),
        "agendados": Agendamento.objects.filter(status="agendado").count(),
        "concluidos": Agendamento.objects.filter(status="concluido").count(),
        "faltou": Agendamento.objects.filter(status="faltou").count(),
        "cancelados": Agendamento.objects.filter(status="cancelado").count(),
    })
