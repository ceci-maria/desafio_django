from django.db.models import Count, Q
from django.utils.dateparse import parse_date
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .models import Agendamento
from .serializers import AgendamentoSerializer


class AgendamentoViewSet(viewsets.ModelViewSet):
    serializer_class = AgendamentoSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["cliente_nome", "telefone"]
    ordering_fields = ["data_hora", "valor", "status", "cliente_nome"]
    ordering = ["data_hora"]

    def get_queryset(self):
        queryset = Agendamento.objects.all()

        servico = self.request.query_params.get("servico")
        status_param = self.request.query_params.get("status")
        data_str = self.request.query_params.get("data")

        if servico:
            queryset = queryset.filter(servico=servico.strip().lower())

        if status_param:
            queryset = queryset.filter(status=status_param.strip().lower())

        if data_str:
            data_filtrada = parse_date(data_str.strip())
            if data_filtrada is None:
                raise ValidationError(
                    {
                        "data": (
                            "Formato de data inválido. "
                            "Use AAAA-MM-DD (ex.: 2027-01-10)."
                        )
                    }
                )
            queryset = queryset.filter(data_hora__date=data_filtrada)

        return queryset

    @action(detail=True, methods=["post"], url_path="marcar_falta")
    def marcar_falta(self, request, pk=None):
        agendamento = self.get_object()

        if agendamento.status != "agendado":
            return Response(
                {
                    "erro": (
                        "Só é possível marcar falta para agendamentos "
                        "com status 'agendado'."
                    ),
                    "status_atual": agendamento.status,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        agendamento.status = "faltou"
        agendamento.save(update_fields=["status"])

        serializer = self.get_serializer(agendamento)
        return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(["GET"])
def resumo(request):
    metricas = Agendamento.objects.aggregate(
        total=Count("id"),
        agendados=Count("id", filter=Q(status="agendado")),
        concluidos=Count("id", filter=Q(status="concluido")),
        faltou=Count("id", filter=Q(status="faltou")),
        cancelados=Count("id", filter=Q(status="cancelado")),
    )
    return Response(metricas, status=status.HTTP_200_OK)
