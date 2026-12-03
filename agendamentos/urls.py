from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AgendamentoViewSet, resumo

router = DefaultRouter()
router.register(r"agendamentos", AgendamentoViewSet, basename="agendamento")

urlpatterns = [
    path("agendamentos/resumo/", resumo, name="agendamento-resumo"),
    path("", include(router.urls)),
]
