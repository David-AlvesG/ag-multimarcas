from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView
from cars.views import (
    CarsListView,
    NewCarCreateView,
    CarDetailView,
    CarUpdateView,
    CarDeleteView,
    generate_car_bio,
    register_interest,
    update_car_status,
)
from accounts.views import register_view, login_view, logout_view


urlpatterns = [
    path('', RedirectView.as_view(pattern_name='cars_list')),
    path('admin/', admin.site.urls),
    path('register/', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('cars/', CarsListView.as_view(), name='cars_list'),
    path('new_car/', NewCarCreateView.as_view(), name='new_car'),
    path('car/<int:pk>/', CarDetailView.as_view(), name='car_detail'),
    path('car/<int:pk>/generate-bio/', generate_car_bio, name='generate_car_bio'),
    path('car/<int:pk>/interest/', register_interest, name='register_interest'),
    path('car/<int:pk>/status/', update_car_status, name='update_car_status'),
    path('car/<int:pk>/update/', CarUpdateView.as_view(), name='car_update'),
    path('car/<int:pk>/delete/', CarDeleteView.as_view(), name='car_delete'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
