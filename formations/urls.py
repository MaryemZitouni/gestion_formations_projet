"""
URLs pour l'application Gestion des Formations
"""

from django.urls import path
from . import views

urlpatterns = [
    # Authentification
    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/directeur/', views.dashboard_directeur, name='dashboard_directeur'),
    path('dashboard/responsable/', views.dashboard_responsable, name='dashboard_responsable'),
    
    # Demandes de formation (Directeur)
    path('demandes/creer/', views.creer_demande, name='creer_demande'),
    path('demandes/<int:demande_id>/formations/', views.selectionner_formations, name='selectionner_formations'),
    path('demandes/<int:demande_id>/employes/', views.selectionner_employes, name='selectionner_employes'),
    path('demandes/<int:demande_id>/recapitulatif/', views.recapitulatif_demande, name='recapitulatif_demande'),
    path('demandes/<int:demande_id>/', views.detail_demande, name='detail_demande'),
    path('demandes/<int:demande_id>/supprimer/', views.supprimer_demande, name='supprimer_demande'),
    path('demandes/<int:demande_id>/pdf/', views.exporter_demande_pdf, name='exporter_demande_pdf'),
    
    # Demandes (Responsable)
    path('responsable/demandes/', views.liste_demandes_responsable, name='liste_demandes_responsable'),
    path('responsable/demandes/<int:demande_id>/traiter/', views.traiter_demande, name='traiter_demande'),
    
    # Formations (Responsable)
    path('responsable/formations/', views.liste_formations, name='liste_formations'),
    path('responsable/formations/creer/', views.creer_formation, name='creer_formation'),
    path('responsable/formations/<int:formation_id>/modifier/', views.modifier_formation, name='modifier_formation'),
    path('responsable/formations/<int:formation_id>/supprimer/', views.supprimer_formation, name='supprimer_formation'),
    
    # Employés (Responsable)
    path('responsable/employes/', views.liste_employes, name='liste_employes'),
    path('responsable/employes/creer/', views.creer_employe, name='creer_employe'),
    path('responsable/employes/<int:employe_id>/modifier/', views.modifier_employe, name='modifier_employe'),
    path('responsable/employes/<int:employe_id>/supprimer/', views.supprimer_employe, name='supprimer_employe'),
]