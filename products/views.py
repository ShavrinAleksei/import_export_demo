from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.http import HttpResponse
from django.core.files.uploadedfile import UploadedFile
from .models import Product
from .resources import ProductResource
from tablib import Dataset

class ProductImportView(APIView):
    def post(self, request):
        file = request.FILES.get('file')
        if not file:
            return Response({'error': 'Нет файла'}, status=400)
        
        dataset = Dataset()
        imported_data = dataset.load(file.read(), format='xlsx')
        
        resource = ProductResource()
        
        result = resource.import_data(
            imported_data,
            dry_run=False,
            use_transactions=True,                    
            rollback_on_validation_errors=True,       
            collect_failed_rows=True                 
        )
        
        if result.has_validation_errors():
            validation_errors = []
            for row in result.invalid_rows:
                error_row = {
                    'row_number': row.number,
                    'values': row.values if hasattr(row, 'values') else None
                }
                
                if row.field_specific_errors:
                    error_row['field_errors'] = {}
                    for field, errors in row.field_specific_errors.items():
                        error_row['field_errors'][field] = [str(e) for e in errors]
                
                if row.non_field_specific_errors:
                    error_row['errors'] = [str(e) for e in row.non_field_specific_errors]
                
                validation_errors.append(error_row)
            
            return Response({
                'success': False,
                'message': 'Ошибки валидации в данных',
                'validation_errors': validation_errors,
                'total_rows': len(imported_data)
            }, status=400)
        
        if result.base_errors:
            errors = []
            for error in result.base_errors:
                errors.append({
                    'error': str(error.error)
                })
            
            return Response({
                'success': False,
                'message': 'Критические ошибки при импорте',
                'errors': errors
            }, status=400)
        
        return Response({
            'success': True,
            'created': result.totals.get('new', 0),
            'updated': result.totals.get('update', 0),
            'deleted': result.totals.get('delete', 0),
            'total_rows': len(imported_data),
            'message': 'Импорт успешно завершен'
        })

class ProductExportView(APIView):
    def get(self, request):
        resource = ProductResource()
        dataset = resource.export()
        
        response = HttpResponse(dataset.xlsx, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename="products.xlsx"'
        return response

class ProductListView(APIView):
    def get(self, request):
        products = Product.objects.all().values('id', 'name', 'price', 'quantity', 'is_active')
        return Response(list(products))