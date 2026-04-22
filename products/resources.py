from import_export import resources, fields
from import_export.widgets import DecimalWidget, IntegerWidget, BooleanWidget
from django.core.exceptions import ValidationError
from .models import Product

class ProductResource(resources.ModelResource):
    name = fields.Field(attribute='name', column_name='name')
    price = fields.Field(
        attribute='price', 
        column_name='price',
        widget=DecimalWidget()
    )
    quantity = fields.Field(
        attribute='quantity',
        column_name='quantity', 
        widget=IntegerWidget()
    )
    is_active = fields.Field(
        attribute='is_active',
        column_name='is_active',
        widget=BooleanWidget()
    )

    class Meta:
        model = Product
        fields = ('id', 'name', 'price', 'quantity', 'is_active')
        import_id_fields = ('name',)

    def before_import_row(self, row, **kwargs):
        errors = {}
        
        name = row.get('name', '')
        if name:
            if len(str(name)) < 2:
                errors['name'] = f'Название должно быть длиннее 2 символов: {name}'
            if len(str(name)) > 200:
                errors['name'] = f'Название слишком длинное: {name}'
        else:
            errors['name'] = 'Название обязательно'
        
        try:
            price = float(row.get('price', 0))
            if price <= 0:
                errors['price'] = f'Цена должна быть больше 0, получено: {price}'
            if price > 1_000_000:
                errors['price'] = f'Цена не может быть больше 1 000 000, получено: {price}'
        except (ValueError, TypeError):
            errors['price'] = f'Некорректное значение цены: {row.get("price")}'
        
        try:
            quantity = int(row.get('quantity', 0))
            if quantity < 0:
                errors['quantity'] = f'Количество не может быть отрицательным, получено: {quantity}'
            if quantity > 999_999:
                errors['quantity'] = f'Количество не может быть больше 999 999, получено: {quantity}'
        except (ValueError, TypeError):
            errors['quantity'] = f'Некорректное значение количества: {row.get("quantity")}'
        
        if errors:
            raise ValidationError(errors)