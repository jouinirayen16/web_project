from rest_framework import serializers
from .models import Offre


class OffreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Offre
        fields = ['id', 'prix', 'delai_jours', 'statut', 'date_proposition',
                  'created_at', 'updated_at', 'transporteur', 'expedition', 'vehicule']
        read_only_fields = ['date_proposition', 'created_at', 'updated_at']
