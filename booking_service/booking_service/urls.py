from django.urls import path, include
from django.views.generic import TemplateView
from django.contrib.auth.views import LogoutView

urlpatterns = [
    path('project/', include('project.urls')),
    # Фронтенд: страницы
    path('', TemplateView.as_view(template_name='room_list.html'), name='home'),
    path('login/', TemplateView.as_view(template_name='login.html'), name='login'),
    path('register/', TemplateView.as_view(template_name='register.html'), name='register'),
    path('rooms/<int:room_id>/', TemplateView.as_view(template_name='room_detail.html'), name='room_detail'),
    path('my-bookings/', TemplateView.as_view(template_name='my_bookings.html'), name='my_bookings'),
]