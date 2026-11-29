from rest_framework.routers import DefaultRouter # Router automático do DRF.
from .views import StationViewSet # ViewSet que fornece endpoints para Station.

router = DefaultRouter(trailing_slash=False)
router.register(r'stations', StationViewSet) # Rotas CRUD (/stations/, /stations/{id}/) e ações customizadas.

urlpatterns = router.urls # Expõe as rotas geradas pelo router.