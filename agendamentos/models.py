
from django.db import models


class Cliente(models.Model):
    nome = models.CharField(max_length=120)
    telefone = models.CharField(max_length=11, unique=True)
    email = models.EmailField(blank=True)
    observacoes = models.TextField(blank=True)

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return self.nome


class Barbeiro(models.Model):
    nome = models.CharField(max_length=120)
    telefone = models.CharField(max_length=11, unique=True)
    comissao_percentual = models.DecimalField(max_digits=4, decimal_places=1)
    ativo = models.BooleanField(default=True)

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return self.nome


class Servico(models.Model):
    nome = models.CharField(max_length=60, unique=True)
    descricao = models.TextField()
    duracao_min = models.PositiveIntegerField()
    preco = models.DecimalField(max_digits=8, decimal_places=2)

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return self.nome


class Agendamento(models.Model):

    STATUS = [
        ("agendado", "Agendado"),
        ("concluido", "Concluído"),
        ("faltou", "Faltou"),
        ("cancelado", "Cancelado"),
    ]

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,
        related_name="agendamentos",
    )

    barbeiro = models.ForeignKey(
        Barbeiro,
        on_delete=models.PROTECT,
        related_name="agendamentos",
    )

    servico = models.ForeignKey(
        Servico,
        on_delete=models.PROTECT,
        related_name="agendamentos",
    )

    data_hora = models.DateTimeField()
    valor = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(
        max_length=9,
        choices=STATUS,
        default="agendado"
    )

    class Meta:
        ordering = ["data_hora"]

    def __str__(self):
        return f"{self.cliente} - {self.servico}"
