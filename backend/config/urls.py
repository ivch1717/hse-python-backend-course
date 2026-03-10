from django.contrib import admin
from django.urls import path, re_path, include
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from django.views.generic import RedirectView


schema_view = get_schema_view(
    openapi.Info(
        title="HW API",
        default_version="v1",
        description="API documentation for homework",
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("posts.urls")),
    # swagger
    re_path(r"^swagger/$", schema_view.with_ui("swagger", cache_timeout=0), name="swagger"),
    re_path(r"^redoc/$", schema_view.with_ui("redoc", cache_timeout=0), name="redoc"),

    path("", RedirectView.as_view(url="/swagger/")),
]
