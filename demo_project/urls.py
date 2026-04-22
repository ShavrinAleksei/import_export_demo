from django.contrib import admin
from django.urls import path
from products.views import ProductListView, ProductImportView, ProductExportView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/products/', ProductListView.as_view()),
    path('api/products/import/', ProductImportView.as_view()),
    path('api/products/export/', ProductExportView.as_view()),
]