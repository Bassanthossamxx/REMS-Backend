from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.tenants.views import ReviewViewSet, TenantViewSet

router = DefaultRouter()
router.register(r"tenants/reviews", ReviewViewSet, basename="tenant-review")
router.register(r"tenants", TenantViewSet, basename="tenant")

urlpatterns = [
    path("", include(router.urls)),
]
