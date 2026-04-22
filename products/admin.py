from django.contrib import admin
from .models import Product
from .resources import ProductResource
from import_export.admin import ImportExportModelAdmin

@admin.register(Product)
class ProductAdmin(ImportExportModelAdmin):
    resource_class = ProductResource
    list_display = ('id', 'name', 'price', 'quantity', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name',)
