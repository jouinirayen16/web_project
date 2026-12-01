from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from transconnect.permissions import IsTransporteur, IsOwnerEntrepriseOrAdmin, est_admin
from .models import Offre
from .serializers import OffreSerializer


class OffreViewSet(viewsets.ModelViewSet):
    serializer_class = OffreSerializer
    filterset_fields = ['statut', 'expedition', 'transporteur', 'vehicule']
    ordering_fields = ['created_at', 'prix', 'delai_jours']
    owner_field = 'transporteur'

    def get_queryset(self):
        user = self.request.user
        queryset = Offre.objects.select_related('transporteur', 'expedition', 'vehicule').order_by('-created_at')
        if est_admin(user):
            return queryset
        entreprise = getattr(user, 'entreprise', None)
        if entreprise is None:
            return queryset.none()
        if user.role == 'transporteur':
            return queryset.filter(transporteur=entreprise)
        if user.role == 'chargeur':
            return queryset.filter(expedition__entreprise=entreprise)
        return queryset.none()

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
        serializer.save(transporteur=entreprise)
