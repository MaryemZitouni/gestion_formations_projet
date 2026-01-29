
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    Utilisateur, Formation, Employe, 
    DemandeFormation, LigneFormation, EmployeDemandeFormation
)


@admin.register(Utilisateur)
class UtilisateurAdmin(UserAdmin):
    """
    Configuration de l'admin pour les utilisateurs
    
    Explications :
    - Hérite de UserAdmin pour garder toutes les fonctionnalités
    - Ajoute les champs personnalisés (role, direction, telephone)
    """
    list_display = ['username', 'email', 'first_name', 'last_name', 'role', 'direction', 'is_active']
    list_filter = ['role', 'is_active', 'is_staff']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'direction']
    
    fieldsets = UserAdmin.fieldsets + (
        ('Informations supplémentaires', {
            'fields': ('role', 'direction', 'telephone')
        }),
    )
    
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Informations supplémentaires', {
            'fields': ('role', 'direction', 'telephone')
        }),
    )


@admin.register(Formation)
class FormationAdmin(admin.ModelAdmin):
    """
    Configuration de l'admin pour les formations
    """
    list_display = [
        'titre', 'organisme', 'duree_jours', 
        'cout_par_personne', 'nb_participants_min', 
        'nb_participants_max', 'active'
    ]
    list_filter = ['active', 'duree_jours']
    search_fields = ['titre', 'description', 'organisme']
    list_editable = ['active']
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('titre', 'description', 'organisme', 'duree_jours')
        }),
        ('Coûts et budgets', {
            'fields': ('cout_par_personne', 'budget_min', 'budget_max')
        }),
        ('Participants', {
            'fields': ('nb_participants_min', 'nb_participants_max')
        }),
        ('Statut', {
            'fields': ('active',)
        }),
    )


@admin.register(Employe)
class EmployeAdmin(admin.ModelAdmin):
    """
    Configuration de l'admin pour les employés
    """
    list_display = ['matricule', 'nom', 'prenom', 'direction', 'poste', 'email']
    list_filter = ['direction']
    search_fields = ['matricule', 'nom', 'prenom', 'email', 'direction']
    
    fieldsets = (
        ('Identification', {
            'fields': ('matricule', 'nom', 'prenom')
        }),
        ('Informations professionnelles', {
            'fields': ('direction', 'poste', 'email')
        }),
    )


class LigneFormationInline(admin.TabularInline):
    """
    Inline pour afficher les formations dans une demande
    
    Explications :
    - TabularInline : affiche les lignes dans un tableau
    - extra=0 : ne pas afficher de lignes vides par défaut
    """
    model = LigneFormation
    extra = 0
    max_num = 3  # Maximum 3 formations par demande


class EmployeDemandeFormationInline(admin.TabularInline):
    """
    Inline pour afficher les employés dans une demande
    """
    model = EmployeDemandeFormation
    extra = 0
    min_num = 2  # Minimum 2 employés
    max_num = 10  # Maximum 10 employés


@admin.register(DemandeFormation)
class DemandeFormationAdmin(admin.ModelAdmin):
    """
    Configuration de l'admin pour les demandes de formation
    """
    list_display = [
        'id', 'directeur', 'statut', 'soumise', 
        'nombre_formations', 'nombre_employes', 
        'date_creation', 'date_soumission'
    ]
    list_filter = ['statut', 'soumise', 'date_creation']
    search_fields = [
        'directeur__username', 
        'directeur__first_name', 
        'directeur__last_name'
    ]
    readonly_fields = ['date_creation', 'date_modification', 'date_soumission']
    
    inlines = [LigneFormationInline, EmployeDemandeFormationInline]
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('directeur', 'statut', 'soumise')
        }),
        ('Commentaires', {
            'fields': ('commentaire_responsable',)
        }),
        ('Dates', {
            'fields': ('date_creation', 'date_modification', 'date_soumission'),
            'classes': ('collapse',)
        }),
    )
    
    def get_readonly_fields(self, request, obj=None):
        """
        Rend les champs en lecture seule si la demande est soumise
        """
        readonly = list(super().get_readonly_fields(request, obj))
        if obj and obj.soumise:
            readonly.extend(['directeur', 'soumise'])
        return readonly