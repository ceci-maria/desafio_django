
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AgendamentoViewSet,
    BarbeiroViewSet,
    ClienteViewSet,
    ServicoViewSet,
    resumo,
)

router = DefaultRouter()

router.register(r"clientes", ClienteViewSet, basename="cliente")
router.register(r"barbeiros", BarbeiroViewSet, basename="barbeiro")
router.register(r"servicos", ServicoViewSet, basename="servico")
router.register(r"agendamentos", AgendamentoViewSet, basename="agendamento")

urlpatterns = [
    path("agendamentos/resumo/", resumo),
    path("", include(router.urls)),
]
