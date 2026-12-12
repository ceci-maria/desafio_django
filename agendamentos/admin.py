
from django.contrib import admin
from .models import Agendamento, Cliente, Barbeiro, Servico


@admin.register(Agendamento)
class AgendamentoAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "cliente",
        "barbeiro",
        "servico",
        "data_hora",
        "valor",
        "status",
    ]

    list_filter = ["servico", "barbeiro", "status", "data_hora"]

    search_fields = [
        "cliente__nome",
        "cliente__telefone",
        "barbeiro__nome",
        "servico__nome",
    ]


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ["id", "nome", "telefone", "email"]
    list_filter = ["email"]
    search_fields = ["nome", "telefone", "email"]


@admin.register(Barbeiro)
class BarbeiroAdmin(admin.ModelAdmin):
    list_display = ["id", "nome", "telefone", "comissao_percentual", "ativo"]
    list_filter = ["ativo"]
    search_fields = ["nome", "telefone"]


@admin.register(Servico)
class ServicoAdmin(admin.ModelAdmin):
    list_display = ["id", "nome", "duracao_min", "preco"]
    list_filter = ["duracao_min"]
    search_fields = ["nome"]
