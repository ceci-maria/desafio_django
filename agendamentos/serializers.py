import re
from django.utils import timezone
from rest_framework import serializers
from .models import Agendamento


class AgendamentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Agendamento
        fields = [
            "id",
            "nome_do_cliente",
            "telefone",
            "servico",
            "data_hora",
            "valor",
            "status",
        ]
        read_only_fields = ["id"]

    def validate_telefone(self, value):
        apenas_digitos = re.sub(r"\D", "", value or "")
        if len(apenas_digitos) not in (10, 11):
            raise serializers.ValidationError(
                "O telefone deve conter 10 ou 11 dígitos (com DDD)."
            )
        return apenas_digitos

    def validate_data_hora(self, value):
        if self.instance is None and value <= timezone.now():
            raise serializers.ValidationError(
                "A data e hora do agendamento devem estar no futuro."
            )
        return value
