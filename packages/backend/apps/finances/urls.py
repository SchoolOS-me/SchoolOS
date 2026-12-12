from django.urls import path

from .fee_views import FeePaymentDetailAPI, FeePaymentListCreateAPI, FeeReportAPI

urlpatterns = [
    path("admin/fee-payments/", FeePaymentListCreateAPI.as_view()),
    path("admin/fee-payments/<uuid:uuid>/", FeePaymentDetailAPI.as_view()),
    path("admin/reports/fees/", FeeReportAPI.as_view()),
]
