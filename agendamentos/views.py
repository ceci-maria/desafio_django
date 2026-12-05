from django.utils.dateparse import parse_date
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from .models import Agendamento
from .serializers import AgendamentoSerializer


class AgendamentoViewSet(viewsets.ModelViewSet):
    serializer_class = AgendamentoSerializer

    def get_queryset(self):
        queryset = Agendamento.objects.all()

        servico = self.request.query_params.get("servico")
        data_str = self.request.query_params.get("data")

        if servico:
            queryset = queryset.filter(servico=servico.strip().lower())

        if data_str:
            data_filtrada = parse_date(data_str)

            if data_filtrada:
                queryset = queryset.filter(data_hora__date=data_filtrada)

        return queryset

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
        return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(["GET"])
def resumo(request):
    return Response({
        "total": Agendamento.objects.count(),
        "agendados": Agendamento.objects.filter(status="agendado").count(),
        "concluidos": Agendamento.objects.filter(status="concluido").count(),
        "faltou": Agendamento.objects.filter(status="faltou").count(),
        "cancelados": Agendamento.objects.filter(status="cancelado").count(),
    })