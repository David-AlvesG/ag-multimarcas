from django.contrib import admin
from cars.models import Car, Brand, InterestedContact


class BrandAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


class CarAdmin(admin.ModelAdmin):
    list_display = ('model', 'brand', 'factory_year', 'model_year', 'value', 'status')
    search_fields = ('model', 'brand')


@admin.register(InterestedContact)
class InterestedContactAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'car', 'created_at')
    search_fields = ('name', 'phone', 'email')


admin.site.register(Brand, BrandAdmin)
admin.site.register(Car, CarAdmin)
