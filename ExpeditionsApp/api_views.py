from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from OffresApp.serializers import OffreSerializer
from transconnect.permissions import IsChargeur, IsOwnerEntrepriseOrAdmin
from .models import Expedition
from .serializers import ExpeditionSerializer


class ExpeditionViewSet(viewsets.ModelViewSet):
    queryset = Expedition.objects.select_related('entreprise').order_by('-created_at')
    serializer_class = ExpeditionSerializer
    filterset_fields = ['statut', 'ville_depart', 'ville_arrive', 'entreprise']
    search_fields = ['reference', 'ville_depart', 'ville_arrive', 'description']
    ordering_fields = ['created_at', 'date_souhaitee', 'poids_kg']

    def get_permissions(self):
        if self.action == 'create':
            return [IsAuthenticated(), IsChargeur()]
        if self.action in ('update', 'partial_update', 'destroy', 'offres'):
            return [IsAuthenticated(), IsOwnerEntrepriseOrAdmin()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        entreprise = getattr(self.request.user, 'entreprise', None)
        if entreprise is None or entreprise.type_entreprise != 'chargeur':
            raise PermissionDenied("Aucune entreprise chargeur n'est associée à votre compte.")
        serializer.save(entreprise=entreprise)

    @action(detail=True, methods=['get'])
    def offres(self, request, pk=None):
        expedition = self.get_object()
        offres = expedition.offres.select_related('transporteur', 'vehicule').order_by('-created_at')
        serializer = OffreSerializer(offres, many=True, context={'request': request})
        return Response(serializer.data)
