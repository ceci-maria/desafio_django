import re
from decimal import Decimal

from django.utils import timezone
from rest_framework import serializers

from .models import Agendamento


class AgendamentoSerializer(serializers.ModelSerializer):
    telefone = serializers.CharField(
        max_length=20,
        help_text="Telefone com DDD (aceita máscara ou apenas dígitos).",
    )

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
        read_only_fields = ["id"]

    def validate_cliente_nome(self, value: str) -> str:
        nome_limpo = (value or "").strip()
        if len(nome_limpo) < 2:
            raise serializers.ValidationError(
                "O nome do cliente deve conter pelo menos 2 caracteres."
            )
        return nome_limpo

    def validate_telefone(self, value: str) -> str:
        apenas_digitos = re.sub(r"\D", "", value or "")
        if len(apenas_digitos) not in (10, 11):
            raise serializers.ValidationError(
                "O telefone deve conter 10 ou 11 dígitos (com DDD)."
            )
        return apenas_digitos

    def validate_valor(self, value: Decimal) -> Decimal:
        if value <= Decimal("0.00"):
            raise serializers.ValidationError(
                "O valor do serviço deve ser maior que zero."
            )
        return value

    def validate_data_hora(self, value):
        alterando_data = (
            self.instance is None or value != self.instance.data_hora
        )
        if alterando_data and value <= timezone.now():
            raise serializers.ValidationError(
                "A data e hora do agendamento devem estar no futuro."
            )
        return value
