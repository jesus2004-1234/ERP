from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='compras_dashboard'),
    path('nueva/', views.requisicion_crear, name='requisicion_crear'),
    path('<int:pk>/imprimir/', views.requisicion_imprimir, name='requisicion_imprimir'),
    path('lista/', views.requisiciones_lista, name='requisiciones_lista'),
]
