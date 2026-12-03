from django.contrib import admin

from .models import Agendamento


@admin.register(Agendamento)
class AgendamentoAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "cliente_nome",
        "telefone_formatado",
        "servico",
        "data_hora",
        "valor_formatado",
        "status",
    )
    list_filter = ("servico", "status", "data_hora")
    search_fields = ("cliente_nome", "telefone")
    ordering = ("data_hora",)
    date_hierarchy = "data_hora"
    list_per_page = 25

    @admin.display(description="Telefone", ordering="telefone")
    def telefone_formatado(self, obj: Agendamento) -> str:
        digits = obj.telefone or ""
        if len(digits) == 11:
            return f"({digits[:2]}) {digits[2:7]}-{digits[7:]}"
        if len(digits) == 10:
            return f"({digits[:2]}) {digits[2:6]}-{digits[6:]}"
        return digits

    @admin.display(description="Valor", ordering="valor")
    def valor_formatado(self, obj: Agendamento) -> str:
        return f"R$ {obj.valor:.2f}".replace(".", ",")
