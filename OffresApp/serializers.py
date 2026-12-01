from copy import copy

from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from .models import Offre


class OffreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Offre
        fields = ['id', 'prix', 'delai_jours', 'statut', 'date_proposition',
                  'created_at', 'updated_at', 'transporteur', 'expedition', 'vehicule']
        read_only_fields = ['statut', 'date_proposition', 'created_at', 'updated_at', 'transporteur']

    def validate(self, attrs):
        if self.instance is not None:
            transporteur = self.instance.transporteur
        else:
            transporteur = getattr(self.context['request'].user, 'entreprise', None)
        vehicule = attrs.get('vehicule', getattr(self.instance, 'vehicule', None))
        if transporteur is None or vehicule is None or vehicule.entreprise_id != transporteur.pk:
            raise serializers.ValidationError({'vehicule': "Le véhicule doit appartenir à votre entreprise."})
        offre = copy(self.instance) if self.instance is not None else Offre()
        for champ, valeur in attrs.items():
            setattr(offre, champ, valeur)
        offre.transporteur = transporteur
        try:
            offre.clean()
        except DjangoValidationError as erreur:
            raise serializers.ValidationError(serializers.as_serializer_error(erreur))
        return attrs
