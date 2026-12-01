from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from transconnect.permissions import IsTransporteur, IsOwnerEntrepriseOrAdmin
from .models import Vehicule
from .serializers import VehiculeSerializer


class VehiculeViewSet(viewsets.ModelViewSet):
    queryset = Vehicule.objects.select_related('entreprise').order_by('-created_at')
    serializer_class = VehiculeSerializer
    filterset_fields = ['type_vehicule', 'disponible', 'entreprise']
    search_fields = ['immatriculation']
    ordering_fields = ['created_at', 'capacite_kg']
    owner_field = 'entreprise'

    def get_permissions(self):
        if self.action == 'create':
            return [IsAuthenticated(), IsTransporteur()]
        if self.action in ('update', 'partial_update', 'destroy'):
            return [IsAuthenticated(), IsOwnerEntrepriseOrAdmin()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        entreprise = getattr(self.request.user, 'entreprise', None)
        if entreprise is None or entreprise.type_entreprise != 'transporteur':
            raise PermissionDenied("Aucune entreprise transporteur n'est associée à votre compte.")
        serializer.save(entreprise=entreprise)
