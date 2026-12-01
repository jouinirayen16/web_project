from rest_framework import viewsets
from .models import Offre
from .serializers import OffreSerializer


class OffreViewSet(viewsets.ModelViewSet):
    serializer_class = OffreSerializer
    filterset_fields = ['statut', 'expedition', 'transporteur', 'vehicule']
    ordering_fields = ['created_at', 'prix', 'delai_jours']

    def get_queryset(self):
        queryset = Offre.objects.select_related('transporteur', 'expedition', 'vehicule').order_by('-created_at')
        return queryset
