
from django.utils import timezone
from rest_framework import serializers
from .models import Agendamento, Barbeiro, Cliente, Servico


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = ["id", "nome", "telefone", "email", "observacoes"]
        read_only_fields = ["id"]

    def validate_telefone(self, value):
        if not value.isdigit() or len(value) not in (10, 11):
            raise serializers.ValidationError(
                "O telefone deve conter 10 ou 11 dígitos."
            )
        return value


class BarbeiroSerializer(serializers.ModelSerializer):
    class Meta:
        model = Barbeiro
        fields = ["id", "nome", "telefone", "comissao_percentual", "ativo"]
        read_only_fields = ["id"]

    def validate_telefone(self, value):
        if not value.isdigit() or len(value) not in (10, 11):
            raise serializers.ValidationError(
                "O telefone deve conter 10 ou 11 dígitos."
            )
        return value


class ServicoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Servico
        fields = ["id", "nome", "descricao", "duracao_min", "preco"]
        read_only_fields = ["id"]


class AgendamentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Agendamento
        fields = [
            "id",
            "cliente",
            "barbeiro",
            "servico",
            "data_hora",
            "valor",
            "status",
        ]
        read_only_fields = ["id"]

    def validate_data_hora(self, value):
        if self.instance is None and value <= timezone.now():
            raise serializers.ValidationError(
                "A data e hora do agendamento devem estar no futuro."
            )
        return value
