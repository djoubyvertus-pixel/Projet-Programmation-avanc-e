# webtravel/applitravel/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('offres/nouvelle/', views.nouvelle_offre, name='nouvelle_offre'),
    
    path('resp/offres/attente/', views.resp_offres_attente, name='resp_offres_attente'),
    path('resp/offres/<int:pk>/', views.resp_offre_detail, name='resp_offre_detail'),

    path('etu/offres/', views.etu_offres_valides, name='etu_offres_valides'),
    path('etu/offres/<int:pk>/', views.etu_offre_detail, name='etu_offre_detail'),
    path('etu/offres/<int:pk>/candidater/', views.etu_candidater, name='etu_candidater'),
    path('etu/candidatures/', views.etu_mes_candidatures, name='etu_mes_candidatures'),

    path('gestion/offres/', views.admin_offres_list, name='admin_offres_list'),
    path('gestion/offres/<int:pk>/', views.admin_offre_detail, name='admin_offre_detail'),
    path('gestion/dashboard/', views.admin_dashboard, name='admin_dashboard'),
]
