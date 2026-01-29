"""
Vues pour l'application Gestion des Formations
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.http import HttpResponse, HttpResponseForbidden
from django.utils import timezone
from datetime import datetime

from .models import (
    Utilisateur, Formation, Employe, 
    DemandeFormation, LigneFormation, EmployeDemandeFormation
)
from .forms import (
    LoginForm, FormationForm, EmployeForm,
    SelectionFormationsForm, SelectionEmployesForm,
    CommentaireResponsableForm
)


# ========================================
# VUES D'AUTHENTIFICATION
# ========================================

def login_view(request):
    """
    Vue de connexion
    
    Explications :
    - GET : affiche le formulaire de connexion
    - POST : traite la connexion
    - Redirige vers le dashboard après connexion
    """
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Bienvenue {user.get_full_name()} !')
            return redirect('dashboard')
    else:
        form = LoginForm()
    
    return render(request, 'formations/login.html', {'form': form})


@login_required
def logout_view(request):
    """
    Vue de déconnexion
    """
    logout(request)
    messages.info(request, 'Vous avez été déconnecté avec succès.')
    return redirect('login')


# ========================================
# DASHBOARD
# ========================================

@login_required
def dashboard(request):
    """
    Tableau de bord - redirige selon le rôle
    
    Explications :
    - Directeur → dashboard_directeur
    - Responsable → dashboard_responsable
    - Admin → dashboard_responsable
    """
    user = request.user
    
    if user.est_directeur():
        return redirect('dashboard_directeur')
    elif user.est_responsable() or user.est_admin():
        return redirect('dashboard_responsable')
    else:
        messages.error(request, 'Rôle non reconnu.')
        return redirect('login')


@login_required
def dashboard_directeur(request):
    """
    Dashboard pour les directeurs
    
    Explications :
    - Affiche les demandes du directeur
    - Permet de créer une nouvelle demande
    """
    if not request.user.est_directeur():
        messages.error(request, 'Accès refusé. Vous n\'êtes pas directeur.')
        return redirect('dashboard')
    
    demandes = DemandeFormation.objects.filter(
        directeur=request.user
    ).prefetch_related('lignes_formation', 'employes')
    
    context = {
        'demandes': demandes,
        'total_demandes': demandes.count(),
        'demandes_en_cours': demandes.filter(statut='EN_COURS').count(),
        'demandes_traitees': demandes.filter(statut='TRAITEE').count(),
    }
    
    return render(request, 'formations/directeur/dashboard.html', context)


@login_required
def dashboard_responsable(request):
    """
    Dashboard pour les responsables de formation
    
    Explications :
    - Affiche toutes les demandes
    - Statistiques globales
    - Liste des formations et employés
    """
    if not (request.user.est_responsable() or request.user.est_admin()):
        messages.error(request, 'Accès refusé.')
        return redirect('dashboard')
    
    # Récupérer toutes les demandes
    demandes = DemandeFormation.objects.all().prefetch_related(
        'lignes_formation', 'employes', 'directeur'
    )
    
    # Statistiques
    total_demandes = demandes.count()
    demandes_envoyees = demandes.filter(statut='ENVOYEE').count()
    demandes_en_cours = demandes.filter(statut='EN_COURS').count()
    demandes_traitees = demandes.filter(statut='TRAITEE').count()
    
    # Dernières demandes
    dernieres_demandes = demandes.order_by('-date_creation')[:5]
    
    context = {
        'total_demandes': total_demandes,
        'demandes_envoyees': demandes_envoyees,
        'demandes_en_cours': demandes_en_cours,
        'demandes_traitees': demandes_traitees,
        'dernieres_demandes': dernieres_demandes,
        'total_formations': Formation.objects.filter(active=True).count(),
        'total_employes': Employe.objects.count(),
    }
    
    return render(request, 'formations/responsable/dashboard.html', context)


# ========================================
# GESTION DES DEMANDES (DIRECTEUR)
# ========================================

@login_required
def creer_demande(request):
    """
    Créer une nouvelle demande de formation (Directeur)
    
    Explications :
    - Crée une demande vide
    - Redirige vers la sélection des formations
    """
    if not request.user.est_directeur():
        return HttpResponseForbidden("Accès refusé")
    
    # Créer une nouvelle demande
    demande = DemandeFormation.objects.create(directeur=request.user)
    messages.success(request, 'Nouvelle demande créée. Veuillez sélectionner les formations.')
    
    return redirect('selectionner_formations', demande_id=demande.id)


@login_required
def selectionner_formations(request, demande_id):
    """
    Sélectionner les formations pour une demande (max 3)
    
    Explications :
    - Étape 1 : sélection des formations
    - Validation : max 3 formations, pas de doublons
    """
    demande = get_object_or_404(DemandeFormation, id=demande_id, directeur=request.user)
    
    # Vérifier que la demande n'est pas déjà soumise
    if demande.soumise:
        messages.warning(request, 'Cette demande a déjà été soumise et ne peut plus être modifiée.')
        return redirect('detail_demande', demande_id=demande.id)
    
    if request.method == 'POST':
        form = SelectionFormationsForm(request.POST)
        if form.is_valid():
            # Supprimer les anciennes lignes de formation
            demande.lignes_formation.all().delete()
            
            # Ajouter les nouvelles formations
            ordre = 1
            for i in range(1, 4):
                formation = form.cleaned_data.get(f'formation_{i}')
                if formation:
                    LigneFormation.objects.create(
                        demande=demande,
                        formation=formation,
                        ordre=ordre
                    )
                    ordre += 1
            
            messages.success(request, 'Formations sélectionnées avec succès.')
            return redirect('selectionner_employes', demande_id=demande.id)
    else:
        # Pré-remplir le formulaire avec les formations existantes
        initial_data = {}
        lignes = demande.lignes_formation.all().order_by('ordre')
        for i, ligne in enumerate(lignes, 1):
            initial_data[f'formation_{i}'] = ligne.formation
        
        form = SelectionFormationsForm(initial=initial_data)
    
    context = {
        'form': form,
        'demande': demande,
    }
    
    return render(request, 'formations/directeur/selectionner_formations.html', context)


@login_required
def selectionner_employes(request, demande_id):
    """
    Sélectionner les employés pour une demande (2 à 10)
    
    Explications :
    - Étape 2 : sélection des employés
    - Validation : min 2, max 10 employés
    - Filtre par direction du directeur
    """
    demande = get_object_or_404(DemandeFormation, id=demande_id, directeur=request.user)
    
    # Vérifier que la demande n'est pas déjà soumise
    if demande.soumise:
        messages.warning(request, 'Cette demande a déjà été soumise et ne peut plus être modifiée.')
        return redirect('detail_demande', demande_id=demande.id)
    
    # Vérifier qu'il y a au moins une formation
    if demande.lignes_formation.count() == 0:
        messages.warning(request, 'Veuillez d\'abord sélectionner au moins une formation.')
        return redirect('selectionner_formations', demande_id=demande.id)
    
    if request.method == 'POST':
        form = SelectionEmployesForm(
            request.POST,
            direction=request.user.direction
        )
        if form.is_valid():
            # Supprimer les anciens employés
            demande.employes.all().delete()
            
            # Ajouter les nouveaux employés
            employes = form.cleaned_data['employes']
            for employe in employes:
                EmployeDemandeFormation.objects.create(
                    demande=demande,
                    employe=employe
                )
            
            messages.success(request, f'{len(employes)} employé(s) sélectionné(s) avec succès.')
            return redirect('recapitulatif_demande', demande_id=demande.id)
    else:
        # Pré-remplir avec les employés existants
        employes_existants = [emp.employe for emp in demande.employes.all()]
        form = SelectionEmployesForm(
            initial={'employes': employes_existants},
            direction=request.user.direction
        )
    
    context = {
        'form': form,
        'demande': demande,
    }
    
    return render(request, 'formations/directeur/selectionner_employes.html', context)


@login_required
def recapitulatif_demande(request, demande_id):
    """
    Récapitulatif de la demande avant soumission
    
    Explications :
    - Étape 3 : récapitulatif et validation finale
    - Permet de soumettre la demande définitivement
    - Une fois soumise, la demande devient non modifiable
    """
    demande = get_object_or_404(DemandeFormation, id=demande_id, directeur=request.user)
    
    # Vérifier que la demande a des formations et des employés
    if demande.lignes_formation.count() == 0:
        messages.warning(request, 'Veuillez d\'abord sélectionner des formations.')
        return redirect('selectionner_formations', demande_id=demande.id)
    
    if demande.employes.count() == 0:
        messages.warning(request, 'Veuillez d\'abord sélectionner des employés.')
        return redirect('selectionner_employes', demande_id=demande.id)
    
    # Soumettre la demande si demandé
    if request.method == 'POST' and not demande.soumise:
        demande.soumise = True
        demande.date_soumission = timezone.now()
        demande.statut = 'ENVOYEE'
        demande.save()
        
        messages.success(request, 'Demande soumise avec succès ! Elle est maintenant en cours de traitement.')
        return redirect('detail_demande', demande_id=demande.id)
    
    # Calculer le coût total
    cout_total = 0
    for ligne in demande.lignes_formation.all():
        cout_total += ligne.cout_total()
    
    context = {
        'demande': demande,
        'cout_total': cout_total,
    }
    
    return render(request, 'formations/directeur/recapitulatif_demande.html', context)


@login_required
def detail_demande(request, demande_id):
    """
    Détail d'une demande
    
    Explications :
    - Affiche tous les détails d'une demande
    - Pour directeur : ses propres demandes seulement
    - Pour responsable : toutes les demandes
    """
    if request.user.est_directeur():
        demande = get_object_or_404(DemandeFormation, id=demande_id, directeur=request.user)
    else:
        demande = get_object_or_404(DemandeFormation, id=demande_id)
    
    # Calculer le coût total
    cout_total = 0
    for ligne in demande.lignes_formation.all():
        cout_total += ligne.cout_total()
    
    context = {
        'demande': demande,
        'cout_total': cout_total,
    }
    
    return render(request, 'formations/detail_demande.html', context)


@login_required
def supprimer_demande(request, demande_id):
    """
    Supprimer une demande (seulement si non soumise)
    """
    demande = get_object_or_404(DemandeFormation, id=demande_id, directeur=request.user)
    
    if demande.soumise:
        messages.error(request, 'Impossible de supprimer une demande déjà soumise.')
        return redirect('detail_demande', demande_id=demande.id)
    
    if request.method == 'POST':
        demande.delete()
        messages.success(request, 'Demande supprimée avec succès.')
        return redirect('dashboard_directeur')
    
    return render(request, 'formations/directeur/confirmer_suppression.html', {'demande': demande})


# ========================================
# GESTION DES DEMANDES (RESPONSABLE)
# ========================================

@login_required
def liste_demandes_responsable(request):
    """
    Liste de toutes les demandes pour le responsable
    
    Explications :
    - Affiche toutes les demandes avec filtres
    - Permet de rechercher et filtrer par statut
    """
    if not (request.user.est_responsable() or request.user.est_admin()):
        return HttpResponseForbidden("Accès refusé")
    
    demandes = DemandeFormation.objects.all().select_related('directeur').prefetch_related(
        'lignes_formation', 'employes'
    )
    
    # Filtres
    statut = request.GET.get('statut')
    if statut:
        demandes = demandes.filter(statut=statut)
    
    recherche = request.GET.get('q')
    if recherche:
        demandes = demandes.filter(
            Q(directeur__first_name__icontains=recherche) |
            Q(directeur__last_name__icontains=recherche) |
            Q(directeur__direction__icontains=recherche)
        )
    
    context = {
        'demandes': demandes.order_by('-date_creation'),
        'statut_filter': statut,
        'recherche': recherche,
    }
    
    return render(request, 'formations/responsable/liste_demandes.html', context)


@login_required
def traiter_demande(request, demande_id):
    """
    Traiter une demande (responsable)
    
    Explications :
    - Permet d'ajouter un commentaire
    - Changer le statut de la demande
    """
    if not (request.user.est_responsable() or request.user.est_admin()):
        return HttpResponseForbidden("Accès refusé")
    
    demande = get_object_or_404(DemandeFormation, id=demande_id)
    
    if request.method == 'POST':
        form = CommentaireResponsableForm(request.POST, instance=demande)
        if form.is_valid():
            form.save()
            messages.success(request, 'Demande mise à jour avec succès.')
            return redirect('detail_demande', demande_id=demande.id)
    else:
        form = CommentaireResponsableForm(instance=demande)
    
    # Calculer le coût total
    cout_total = 0
    for ligne in demande.lignes_formation.all():
        cout_total += ligne.cout_total()
    
    context = {
        'demande': demande,
        'form': form,
        'cout_total': cout_total,
    }
    
    return render(request, 'formations/responsable/traiter_demande.html', context)


# ========================================
# GESTION DES FORMATIONS (RESPONSABLE)
# ========================================

@login_required
def liste_formations(request):
    """
    Liste des formations (responsable)
    """
    if not (request.user.est_responsable() or request.user.est_admin()):
        return HttpResponseForbidden("Accès refusé")
    
    formations = Formation.objects.all()
    
    # Filtre actif/inactif
    actif = request.GET.get('actif')
    if actif == '1':
        formations = formations.filter(active=True)
    elif actif == '0':
        formations = formations.filter(active=False)
    
    context = {
        'formations': formations.order_by('titre'),
        'actif_filter': actif,
    }
    
    return render(request, 'formations/responsable/liste_formations.html', context)


@login_required
def creer_formation(request):
    """
    Créer une nouvelle formation (responsable)
    """
    if not (request.user.est_responsable() or request.user.est_admin()):
        return HttpResponseForbidden("Accès refusé")
    
    if request.method == 'POST':
        form = FormationForm(request.POST)
        if form.is_valid():
            formation = form.save()
            messages.success(request, f'Formation "{formation.titre}" créée avec succès.')
            return redirect('liste_formations')
    else:
        form = FormationForm()
    
    context = {
        'form': form,
        'titre_page': 'Créer une formation',
    }
    
    return render(request, 'formations/responsable/form_formation.html', context)


@login_required
def modifier_formation(request, formation_id):
    """
    Modifier une formation (responsable)
    """
    if not (request.user.est_responsable() or request.user.est_admin()):
        return HttpResponseForbidden("Accès refusé")
    
    formation = get_object_or_404(Formation, id=formation_id)
    
    if request.method == 'POST':
        form = FormationForm(request.POST, instance=formation)
        if form.is_valid():
            form.save()
            messages.success(request, f'Formation "{formation.titre}" modifiée avec succès.')
            return redirect('liste_formations')
    else:
        form = FormationForm(instance=formation)
    
    context = {
        'form': form,
        'formation': formation,
        'titre_page': 'Modifier une formation',
    }
    
    return render(request, 'formations/responsable/form_formation.html', context)


@login_required
def supprimer_formation(request, formation_id):
    """
    Supprimer une formation (responsable)
    """
    if not (request.user.est_responsable() or request.user.est_admin()):
        return HttpResponseForbidden("Accès refusé")
    
    formation = get_object_or_404(Formation, id=formation_id)
    
    if request.method == 'POST':
        titre = formation.titre
        formation.delete()
        messages.success(request, f'Formation "{titre}" supprimée avec succès.')
        return redirect('liste_formations')
    
    context = {
        'formation': formation,
    }
    
    return render(request, 'formations/responsable/confirmer_suppression_formation.html', context)


# ========================================
# GESTION DES EMPLOYÉS (RESPONSABLE)
# ========================================

@login_required
def liste_employes(request):
    """
    Liste des employés (responsable)
    """
    if not (request.user.est_responsable() or request.user.est_admin()):
        return HttpResponseForbidden("Accès refusé")
    
    employes = Employe.objects.all()
    
    # Filtre par direction
    direction = request.GET.get('direction')
    if direction:
        employes = employes.filter(direction=direction)
    
    # Recherche
    recherche = request.GET.get('q')
    if recherche:
        employes = employes.filter(
            Q(matricule__icontains=recherche) |
            Q(nom__icontains=recherche) |
            Q(prenom__icontains=recherche) |
            Q(email__icontains=recherche)
        )
    
    # Liste des directions pour le filtre
    directions = Employe.objects.values_list('direction', flat=True).distinct().order_by('direction')
    
    context = {
        'employes': employes.order_by('nom', 'prenom'),
        'directions': directions,
        'direction_filter': direction,
        'recherche': recherche,
    }
    
    return render(request, 'formations/responsable/liste_employes.html', context)


@login_required
def creer_employe(request):
    """
    Créer un nouvel employé (responsable)
    """
    if not (request.user.est_responsable() or request.user.est_admin()):
        return HttpResponseForbidden("Accès refusé")
    
    if request.method == 'POST':
        form = EmployeForm(request.POST)
        if form.is_valid():
            employe = form.save()
            messages.success(request, f'Employé "{employe.get_nom_complet()}" créé avec succès.')
            return redirect('liste_employes')
    else:
        form = EmployeForm()
    
    context = {
        'form': form,
        'titre_page': 'Créer un employé',
    }
    
    return render(request, 'formations/responsable/form_employe.html', context)


@login_required
def modifier_employe(request, employe_id):
    """
    Modifier un employé (responsable)
    """
    if not (request.user.est_responsable() or request.user.est_admin()):
        return HttpResponseForbidden("Accès refusé")
    
    employe = get_object_or_404(Employe, id=employe_id)
    
    if request.method == 'POST':
        form = EmployeForm(request.POST, instance=employe)
        if form.is_valid():
            form.save()
            messages.success(request, f'Employé "{employe.get_nom_complet()}" modifié avec succès.')
            return redirect('liste_employes')
    else:
        form = EmployeForm(instance=employe)
    
    context = {
        'form': form,
        'employe': employe,
        'titre_page': 'Modifier un employé',
    }
    
    return render(request, 'formations/responsable/form_employe.html', context)


@login_required
def supprimer_employe(request, employe_id):
    """
    Supprimer un employé (responsable)
    """
    if not (request.user.est_responsable() or request.user.est_admin()):
        return HttpResponseForbidden("Accès refusé")
    
    employe = get_object_or_404(Employe, id=employe_id)
    
    if request.method == 'POST':
        nom = employe.get_nom_complet()
        employe.delete()
        messages.success(request, f'Employé "{nom}" supprimé avec succès.')
        return redirect('liste_employes')
    
    context = {
        'employe': employe,
    }
    
    return render(request, 'formations/responsable/confirmer_suppression_employe.html', context)


# ========================================
# EXPORT PDF
# ========================================

@login_required
def exporter_demande_pdf(request, demande_id):
    """
    Exporter une demande en PDF
    
    Explications :
    - Génère un PDF complet de la demande
    - Accessible par le directeur (sa demande) ou le responsable (toutes)
    """
    from .pdf_utils import generer_pdf_demande
    
    # Vérifier les permissions
    if request.user.est_directeur():
        demande = get_object_or_404(DemandeFormation, id=demande_id, directeur=request.user)
    elif request.user.est_responsable() or request.user.est_admin():
        demande = get_object_or_404(DemandeFormation, id=demande_id)
    else:
        return HttpResponseForbidden("Accès refusé")
    
    # Générer et retourner le PDF
    return generer_pdf_demande(demande)