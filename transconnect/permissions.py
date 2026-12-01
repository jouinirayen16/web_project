from rest_framework import permissions


def est_admin(user):
    return bool(user and user.is_authenticated and user.role == 'administrateur')


class IsChargeur(permissions.BasePermission):
    message = "Réservé aux chargeurs."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == 'chargeur'
        )


class IsTransporteur(permissions.BasePermission):
    message = "Réservé aux transporteurs."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == 'transporteur'
        )


class IsOwnerEntrepriseOrAdmin(permissions.BasePermission):
    message = "Vous n'êtes pas propriétaire de cette ressource."

    def has_object_permission(self, request, view, obj):
        if est_admin(request.user):
            return True
        entreprise = getattr(request.user, 'entreprise', None)
        if entreprise is None:
            return False
        owner_field = getattr(view, 'owner_field', 'entreprise')
        return getattr(obj, f'{owner_field}_id') == entreprise.pk
