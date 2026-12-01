from django.contrib import admin
from .models import Agendamento


class AgendamentoAdmin(admin.ModelAdmin):

    list_display = [
        'id',
        'cliente_nome',
        'telefone',
        'servico',
        'data_hora',
        'valor',
        'status'
    ]

    list_filter = ['servico', 'status', 'data_hora']

    search_fields = ['cliente_nome', 'telefone']


admin.site.register(Agendamento, AgendamentoAdmin)