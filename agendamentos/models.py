from django.db import models


class Agendamento(models.Model):

    SERVICOS = [
        ('corte', 'Corte'),
        ('barba', 'Barba'),
        ('combo', 'Combo'),
    ]

    STATUS = [
        ('agendado', 'Agendado'),
        ('concluido', 'Concluído'),
        ('faltou', 'Faltou'),
        ('cancelado', 'Cancelado'),
    ]

    cliente_nome = models.CharField(max_length=100)
    telefone = models.CharField(max_length=11)
    servico = models.CharField(max_length=5, choices=SERVICOS)
    data_hora = models.DateTimeField()
    valor = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(max_length=9, choices=STATUS, default='agendado')

    class Meta:
        ordering = ['data_hora']

    def __str__(self):
        return f"{self.cliente_nome} - {self.servico}"