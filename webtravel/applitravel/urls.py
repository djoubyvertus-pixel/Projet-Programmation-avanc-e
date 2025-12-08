# webtravel/applitravel/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('offres/nouvelle/', views.nouvelle_offre, name='nouvelle_offre'),
    
    path('resp/offres/attente/', views.resp_offres_attente, name='resp_offres_attente'),
    path('resp/offres/<int:pk>/', views.resp_offre_detail, name='resp_offre_detail'),
]
