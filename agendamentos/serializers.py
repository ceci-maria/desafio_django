import re
from django.utils import timezone
from rest_framework import serializers
from .models import Agendamento


class AgendamentoSerializer(serializers.ModelSerializer):
    telefone = serializers.CharField(max_length=20)

    class Meta:
        model = Agendamento
        fields = [
            "id",
            "cliente_nome",
            "telefone",
            "servico",
            "data_hora",
            "valor",
            "status",
        ]
        read_only_fields = ["id", "status"]

    def validate_telefone(self, value):
        apenas_digitos = re.sub(r"\D", "", value or "")
        if len(apenas_digitos) not in (10, 11):
            raise serializers.ValidationError(
                "O telefone deve conter 10 ou 11 dígitos (com DDD)."
            )
        return apenas_digitos

    def validate_valor(self, value):
        if value <= 0:
            raise serializers.ValidationError("O valor deve ser maior que zero.")
        return value

    def validate_cliente_nome(self, value):
        nome = value.strip()
        if len(nome) < 2 or nome.isnumeric():
            raise serializers.ValidationError(
                "O nome do cliente deve ter pelo menos 2 caracteres e não pode conter apenas números."
            )
        return nome

    def validate_data_hora(self, value):
        if self.instance is None and value <= timezone.now():
            raise serializers.ValidationError(
                "A data e hora do agendamento devem estar no futuro."
            )
        return value
