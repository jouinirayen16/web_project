from rest_framework.routers import DefaultRouter
from EntrepriseApp.api_views import EntrepriseViewSet
from ExpeditionsApp.api_views import ExpeditionViewSet
from OffresApp.api_views import OffreViewSet
from VehiculesApp.api_views import VehiculeViewSet

router = DefaultRouter()
router.register('entreprises', EntrepriseViewSet, basename='entreprise')
router.register('expeditions', ExpeditionViewSet, basename='expedition')
router.register('vehicules', VehiculeViewSet, basename='vehicule')
router.register('offres', OffreViewSet, basename='offre')

urlpatterns = router.urls
