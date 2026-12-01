from rest_framework import serializers
from .models import Vehicule


class VehiculeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicule
        fields = ['id', 'immatriculation', 'type_vehicule', 'capacite_kg', 'disponible',
                  'created_at', 'updated_at', 'entreprise']
        read_only_fields = ['created_at', 'updated_at', 'entreprise']
