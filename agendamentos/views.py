from django.utils.dateparse import parse_date
from django.db.models import Count, Q
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from .models import Agendamento
from .serializers import AgendamentoSerializer


class AgendamentoViewSet(viewsets.ModelViewSet):
    serializer_class = AgendamentoSerializer

    def get_queryset(self):
        queryset = Agendamento.objects.all()

        servico = self.request.query_params.get("servico")
        data_param = self.request.query_params.get("data")

        if servico:
            queryset = queryset.filter(servico=servico.strip().lower())

        if data_param is not None:
            try:
                data_filtrada = parse_date(data_param)
            except ValueError:
                raise ValidationError(
                    {"detail": "Data inválida. Use o formato AAAA-MM-DD."}
                )
            if data_filtrada is None:
                raise ValidationError(
                    {"detail": "Data inválida. Use o formato AAAA-MM-DD."}
                )
            queryset = queryset.filter(data_hora__date=data_filtrada)

        return queryset

    @action(detail=True, methods=["post"], url_path="marcar_falta")
    def marcar_falta(self, request, pk=None):
        return self._alterar_status(pk, "faltou")

    @action(detail=True, methods=["post"], url_path="concluir")
    def concluir(self, request, pk=None):
        return self._alterar_status(pk, "concluido")

    @action(detail=True, methods=["post"], url_path="cancelar")
    def cancelar(self, request, pk=None):
        return self._alterar_status(pk, "cancelado")

    def _alterar_status(self, pk, novo_status):
        agendamento = self.get_object()
        if agendamento.status != "agendado":
            return Response(
                {"detail": "A ação só é permitida para agendamentos com status 'agendado'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        agendamento.status = novo_status
        agendamento.save(update_fields=["status"])
        return Response(self.get_serializer(agendamento).data, status=status.HTTP_200_OK)


@api_view(["GET"])
def resumo(request):
    contagens = Agendamento.objects.aggregate(
        total=Count("id"),
        agendado=Count("id", filter=Q(status="agendado")),
        concluido=Count("id", filter=Q(status="concluido")),
        faltou=Count("id", filter=Q(status="faltou")),
        cancelado=Count("id", filter=Q(status="cancelado")),
    )
    return Response({
        "total": contagens["total"],
        "agendados": contagens["agendado"],
        "concluidos": contagens["concluido"],
        "faltou": contagens["faltou"],
        "cancelados": contagens["cancelado"],
    })