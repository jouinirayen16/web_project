from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from OffresApp.serializers import OffreSerializer
from .models import Expedition
from .serializers import ExpeditionSerializer


class ExpeditionViewSet(viewsets.ModelViewSet):
    queryset = Expedition.objects.select_related('entreprise').order_by('-created_at')
    serializer_class = ExpeditionSerializer
    filterset_fields = ['statut', 'ville_depart', 'ville_arrive', 'entreprise']
    search_fields = ['reference', 'ville_depart', 'ville_arrive', 'description']
    ordering_fields = ['created_at', 'date_souhaitee', 'poids_kg']

    @action(detail=True, methods=['get'])
    def offres(self, request, pk=None):
        expedition = self.get_object()
        offres = expedition.offres.select_related('transporteur', 'vehicule').order_by('-created_at')
        serializer = OffreSerializer(offres, many=True, context={'request': request})
        return Response(serializer.data)
