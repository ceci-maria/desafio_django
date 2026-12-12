from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    AgendamentoViewSet,
    BarbeiroViewSet,
    ClienteViewSet,
    ServicoViewSet,
)

router = DefaultRouter()
router.register(r"clientes", ClienteViewSet, basename="cliente")
router.register(r"barbeiros", BarbeiroViewSet, basename="barbeiro")
router.register(r"servicos", ServicoViewSet, basename="servico")
router.register(r"agendamentos", AgendamentoViewSet, basename="agendamento")

urlpatterns = [
    path("", include(router.urls)),
]
