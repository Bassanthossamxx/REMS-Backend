from django.urls import path

from apps.payments.views import (
    CompanyPaymentSummaryView,
    OccasionalPaymentAllListView,
    OwnerPaymentCreateView,
    OwnerPaymentSummaryView,
    UnitPaymentDetailView,
    UnitPaymentListCreateView,
    UnitPaymentSummaryView,
)

urlpatterns = [
    # Occasional payments CRUD per unit
    path(
        "occasional/payments/unit/<int:unit_id>/",
        UnitPaymentListCreateView.as_view(),
        name="unit-payments-list-create",
    ),
    path(
        "occasional/payments/unit/<int:unit_id>/<int:pk>/",
        UnitPaymentDetailView.as_view(),
        name="unit-payments-detail",
    ),
    # All occasional payments across units
    path(
        "occasional/payments/",
        OccasionalPaymentAllListView.as_view(),
        name="all-occasional-payments",
    ),
    # Analytics and owner payouts
    path(
        "all/payments/owner/<int:owner_id>/",
        OwnerPaymentSummaryView.as_view(),
        name="owner-payments-summary",
    ),
    path(
        "payments/owner/<int:owner_id>/pay/",
        OwnerPaymentCreateView.as_view(),
        name="owner-payments-create",
    ),
    path(
        "all/payments/unit/<int:unit_id>/",
        UnitPaymentSummaryView.as_view(),
        name="unit-payments-summary",
    ),
    # Company shares
    path(
        "all/payments/me/",
        CompanyPaymentSummaryView.as_view(),
        name="company-payments-summary",
    ),
]
