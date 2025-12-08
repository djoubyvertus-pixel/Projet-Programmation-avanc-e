# webtravel/applitravel/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('offres/nouvelle/', views.nouvelle_offre, name='nouvelle_offre'),
]
