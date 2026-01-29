
# -*- coding: utf-8 -*-

"""
Script pour creer des donnees de test
À exécuter avec : python manage.py shell < create_test_data.py
"""

from formations.models import Utilisateur, Formation, Employe
from django.contrib.auth.hashers import make_password

print("Creation des donnees de test...")

# Supprimer les anciennes données (optionnel)
# Formation.objects.all().delete()
# Employe.objects.all().delete()
# Utilisateur.objects.filter(is_superuser=False).delete()

# ===== UTILISATEURS =====
print("\n Creation des utilisateurs...")

# Directeur 1
directeur1, created = Utilisateur.objects.get_or_create(
    username='directeur1',
    defaults={
        'password': make_password('directeur123'),
        'first_name': 'Marie',
        'last_name': 'Martin',
        'email': 'marie.martin@entreprise.tn',
        'role': 'DIRECTEUR',
        'direction': 'Direction des Ressources Humaines',
        'telephone': '+216 71 123 456',
        'is_active': True,
        'is_staff': False,
    }
)
print(f"Directeur 1: {directeur1.username} ({'créé' if created else 'existe déjà'})")

# Directeur 2
directeur2, created = Utilisateur.objects.get_or_create(
    username='directeur2',
    defaults={
        'password': make_password('directeur123'),
        'first_name': 'Ahmed',
        'last_name': 'Ben Ali',
        'email': 'ahmed.benali@entreprise.tn',
        'role': 'DIRECTEUR',
        'direction': 'Direction Informatique',
        'telephone': '+216 71 234 567',
        'is_active': True,
        'is_staff': False,
    }
)
print(f"Directeur 2: {directeur2.username} ({'créé' if created else 'existe déjà'})")

# Responsable
responsable, created = Utilisateur.objects.get_or_create(
    username='responsable1',
    defaults={
        'password': make_password('responsable123'),
        'first_name': 'Fatma',
        'last_name': 'Trabelsi',
        'email': 'fatma.trabelsi@entreprise.tn',
        'role': 'RESPONSABLE',
        'direction': 'Direction Formation',
        'telephone': '+216 71 345 678',
        'is_active': True,
        'is_staff': False,
    }
)
print(f"Responsable: {responsable.username} ({'cree' if created else 'existe deja'})")

# ===== FORMATIONS =====
print("\n Creation des formations...")

formations_data = [
    {
        'titre': 'Formation Python Advance',
        'description': 'Maitrise du langage Python pour le developpement d\'applications',
        'organisme': 'Centre de Formation TechPro',
        'duree_jours': 5,
        'cout_par_personne': 1500.00,
        'budget_min': 3000.00,
        'budget_max': 15000.00,
        'nb_participants_min': 2,
        'nb_participants_max': 10,
        'active': True,
    },
    {
        'titre': 'Django et Developpement Web',
        'description': 'Creer des applications web professionnelles avec Django',
        'organisme': 'WebAcademy Tunisie',
        'duree_jours': 4,
        'cout_par_personne': 1200.00,
        'budget_min': 2400.00,
        'budget_max': 12000.00,
        'nb_participants_min': 2,
        'nb_participants_max': 10,
        'active': True,
    },
    {
        'titre': 'Gestion de Projet Agile',
        'description': 'Methodologies Agile et Scrum pour la gestion de projet',
        'organisme': 'Institut de Management',
        'duree_jours': 3,
        'cout_par_personne': 900.00,
        'budget_min': 1800.00,
        'budget_max': 9000.00,
        'nb_participants_min': 2,
        'nb_participants_max': 10,
        'active': True,
    },
    {
        'titre': 'Cybersecurity et Protection des Donnees',
        'description': 'Securiser les systemes d\'information',
        'organisme': 'CyberSec Institute',
        'duree_jours': 6,
        'cout_par_personne': 2000.00,
        'budget_min': 4000.00,
        'budget_max': 20000.00,
        'nb_participants_min': 2,
        'nb_participants_max': 10,
        'active': True,
    },
    {
        'titre': 'Leadership et Management',
        'description': 'Developper ses competences en leadership',
        'organisme': 'École de Management',
        'duree_jours': 2,
        'cout_par_personne': 800.00,
        'budget_min': 1600.00,
        'budget_max': 8000.00,
        'nb_participants_min': 2,
        'nb_participants_max': 10,
        'active': True,
    },
]

for data in formations_data:
    formation, created = Formation.objects.get_or_create(
        titre=data['titre'],
        defaults=data
    )
    print(f" Formation: {formation.titre} ({'cree' if created else 'existe deja'})")

# ===== EMPLOYÉS =====
print("\n Creation des employes...")

employes_data = [
    # Direction RH
    {
        'matricule': 'EMP001',
        'nom': 'Dupont',
        'prenom': 'Jean',
        'email': 'jean.dupont@entreprise.tn',
        'direction': 'Direction des Ressources Humaines',
        'poste': 'Développeur',
    },
    {
        'matricule': 'EMP002',
        'nom': 'Bernard',
        'prenom': 'Sophie',
        'email': 'sophie.bernard@entreprise.tn',
        'direction': 'Direction des Ressources Humaines',
        'poste': 'Analyste',
    },
    {
        'matricule': 'EMP003',
        'nom': 'Dubois',
        'prenom': 'Pierre',
        'email': 'pierre.dubois@entreprise.tn',
        'direction': 'Direction des Ressources Humaines',
        'poste': 'Chef de projet',
    },
    # Direction Informatique
    {
        'matricule': 'EMP004',
        'nom': 'Moreau',
        'prenom': 'Claire',
        'email': 'claire.moreau@entreprise.tn',
        'direction': 'Direction Informatique',
        'poste': 'Développeur Senior',
    },
    {
        'matricule': 'EMP005',
        'nom': 'Petit',
        'prenom': 'Luc',
        'email': 'luc.petit@entreprise.tn',
        'direction': 'Direction Informatique',
        'poste': 'Administrateur Système',
    },
    {
        'matricule': 'EMP006',
        'nom': 'Roux',
        'prenom': 'Julie',
        'email': 'julie.roux@entreprise.tn',
        'direction': 'Direction Informatique',
        'poste': 'Développeur Web',
    },
    {
        'matricule': 'EMP007',
        'nom': 'Garcia',
        'prenom': 'Marc',
        'email': 'marc.garcia@entreprise.tn',
        'direction': 'Direction Informatique',
        'poste': 'Data Analyst',
    },
    {
        'matricule': 'EMP008',
        'nom': 'Martinez',
        'prenom': 'Emma',
        'email': 'emma.martinez@entreprise.tn',
        'direction': 'Direction Informatique',
        'poste': 'Designer UX/UI',
    },
    {
        'matricule': 'EMP009',
        'nom': 'Lopez',
        'prenom': 'Thomas',
        'email': 'thomas.lopez@entreprise.tn',
        'direction': 'Direction Informatique',
        'poste': 'DevOps Engineer',
    },
    {
        'matricule': 'EMP010',
        'nom': 'Simon',
        'prenom': 'Sarah',
        'email': 'sarah.simon@entreprise.tn',
        'direction': 'Direction Informatique',
        'poste': 'Scrum Master',
    },
]

for data in employes_data:
    employe, created = Employe.objects.get_or_create(
        matricule=data['matricule'],
        defaults=data
    )
    print(f" Employé: {employe.matricule} - {employe.get_nom_complet()} ({'créé' if created else 'existe déjà'})")

print("\n Données de test crees avec succes !")
print("\n Identifiants de connexion :")
print("=" * 50)
print("\nDirecteur 1:")
print("  Username: directeur1")
print("  Password: directeur123")
print("  Direction: Direction des Ressources Humaines")
print("\nDirecteur 2:")
print("  Username: directeur2")
print("  Password: directeur123")
print("  Direction: Direction Informatique")
print("\nResponsable:")
print("  Username: responsable1")
print("  Password: responsable123")
print("\n" + "=" * 50)
print("\n Vous pouvez maintenant vous connecter à l'application !")