

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError


class Utilisateur(AbstractUser):
    """
    Modèle utilisateur personnalisé avec rôles
    
    Explications :
    - AbstractUser : hérite du modèle User de Django avec tous ses champs (username, password, etc.)
    - ROLE_CHOICES : liste des rôles possibles
    - role : champ qui stocke le rôle de l'utilisateur
    """
    ROLE_CHOICES = [
        ('ADMIN', 'Administrateur'),
        ('DIRECTEUR', 'Directeur de Direction'),
        ('RESPONSABLE', 'Responsable de Formation'),
    ]
    
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='DIRECTEUR',
        verbose_name='Rôle'
    )
    
    direction = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        verbose_name='Direction'
    )
    
    telephone = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name='Téléphone'
    )
    
    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.get_role_display()})"
    
    def est_directeur(self):
        """Vérifie si l'utilisateur est un directeur"""
        return self.role == 'DIRECTEUR'
    
    def est_responsable(self):
        """Vérifie si l'utilisateur est un responsable de formation"""
        return self.role == 'RESPONSABLE'
    
    def est_admin(self):
        """Vérifie si l'utilisateur est un administrateur"""
        return self.role == 'ADMIN' or self.is_superuser


class Formation(models.Model):
    """
    Modèle pour les formations
    
    Explications :
    - Chaque formation a un titre, une description, un coût, etc.
    - budget_min et budget_max : fourchette de budget
    - nb_participants_min/max : nombre de participants autorisés
    """
    titre = models.CharField(
        max_length=200,
        verbose_name='Titre de la formation'
    )
    
    description = models.TextField(
        verbose_name='Description',
        blank=True
    )
    
    organisme = models.CharField(
        max_length=200,
        verbose_name='Organisme de formation',
        blank=True
    )
    
    duree_jours = models.IntegerField(
        verbose_name='Durée (en jours)',
        validators=[MinValueValidator(1)],
        default=1
    )
    
    cout_par_personne = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Coût par personne (DT)',
        validators=[MinValueValidator(0)]
    )
    
    budget_min = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Budget minimum (DT)',
        validators=[MinValueValidator(0)],
        help_text='Budget minimum requis pour cette formation'
    )
    
    budget_max = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Budget maximum (DT)',
        validators=[MinValueValidator(0)],
        help_text='Budget maximum alloué pour cette formation'
    )
    
    nb_participants_min = models.IntegerField(
        verbose_name='Nombre minimum de participants',
        validators=[MinValueValidator(1)],
        default=2
    )
    
    nb_participants_max = models.IntegerField(
        verbose_name='Nombre maximum de participants',
        validators=[MinValueValidator(1)],
        default=10
    )
    
    date_creation = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Date de création'
    )
    
    date_modification = models.DateTimeField(
        auto_now=True,
        verbose_name='Date de modification'
    )
    
    active = models.BooleanField(
        default=True,
        verbose_name='Formation active'
    )
    
    class Meta:
        verbose_name = 'Formation'
        verbose_name_plural = 'Formations'
        ordering = ['titre']
    
    def __str__(self):
        return self.titre
    
    def clean(self):
        """Validation personnalisée"""
        if self.budget_max and self.budget_min and self.budget_max < self.budget_min:
            raise ValidationError('Le budget maximum doit être supérieur au budget minimum')
        
        if self.nb_participants_max < self.nb_participants_min:
            raise ValidationError('Le nombre maximum de participants doit être supérieur au minimum')


class Employe(models.Model):
    """
    Modèle pour les employés participant aux formations
    
    Explications :
    - Stocke les informations des employés
    - direction : permet de filtrer les employés par direction
    """
    matricule = models.CharField(
        max_length=50,
        unique=True,
        verbose_name='Matricule'
    )
    
    nom = models.CharField(
        max_length=100,
        verbose_name='Nom'
    )
    
    prenom = models.CharField(
        max_length=100,
        verbose_name='Prénom'
    )
    
    email = models.EmailField(
        verbose_name='Email',
        blank=True
    )
    
    direction = models.CharField(
        max_length=200,
        verbose_name='Direction'
    )
    
    poste = models.CharField(
        max_length=200,
        verbose_name='Poste',
        blank=True
    )
    
    date_creation = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Date de création'
    )
    
    class Meta:
        verbose_name = 'Employé'
        verbose_name_plural = 'Employés'
        ordering = ['nom', 'prenom']
    
    def __str__(self):
        return f"{self.nom} {self.prenom} ({self.matricule})"
    
    def get_nom_complet(self):
        """Retourne le nom complet de l'employé"""
        return f"{self.prenom} {self.nom}"


class DemandeFormation(models.Model):
    """
    Modèle pour les demandes de formation
    
    Explications :
    - Créée par un directeur
    - Contient jusqu'à 3 formations
    - Statut : envoyée, en cours, traitée
    - Une fois envoyée (soumise=True), elle ne peut plus être modifiée
    """
    STATUT_CHOICES = [
        ('ENVOYEE', 'Envoyée'),
        ('EN_COURS', 'En cours de traitement'),
        ('TRAITEE', 'Traitée'),
    ]
    
    directeur = models.ForeignKey(
        Utilisateur,
        on_delete=models.CASCADE,
        related_name='demandes',
        verbose_name='Directeur'
    )
    
    date_creation = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Date de création'
    )
    
    date_modification = models.DateTimeField(
        auto_now=True,
        verbose_name='Date de modification'
    )
    
    date_soumission = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Date de soumission'
    )
    
    soumise = models.BooleanField(
        default=False,
        verbose_name='Demande soumise'
    )
    
    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default='ENVOYEE',
        verbose_name='Statut'
    )
    
    commentaire_responsable = models.TextField(
        blank=True,
        verbose_name='Commentaire du responsable'
    )
    
    class Meta:
        verbose_name = 'Demande de formation'
        verbose_name_plural = 'Demandes de formation'
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"Demande #{self.id} - {self.directeur.get_full_name()} - {self.get_statut_display()}"
    
    def peut_etre_modifiee(self):
        """Vérifie si la demande peut encore être modifiée"""
        return not self.soumise
    
    def nombre_formations(self):
        """Retourne le nombre de formations dans cette demande"""
        return self.lignes_formation.count()
    
    def nombre_employes(self):
        """Retourne le nombre d'employés dans cette demande"""
        return self.employes.count()
    
    def cout_total(self):
        """Calcule le coût total de la demande"""
        total = 0
        for ligne in self.lignes_formation.all():
            total += ligne.cout_total()
        return total


class LigneFormation(models.Model):
    """
    Ligne de formation dans une demande
    
    Explications :
    - Relie une demande à une formation spécifique
    - Une demande peut avoir maximum 3 lignes
    """
    demande = models.ForeignKey(
        DemandeFormation,
        on_delete=models.CASCADE,
        related_name='lignes_formation',
        verbose_name='Demande'
    )
    
    formation = models.ForeignKey(
        Formation,
        on_delete=models.CASCADE,
        verbose_name='Formation'
    )
    
    ordre = models.IntegerField(
        verbose_name='Ordre',
        validators=[MinValueValidator(1), MaxValueValidator(3)],
        default=1
    )
    
    class Meta:
        verbose_name = 'Ligne de formation'
        verbose_name_plural = 'Lignes de formation'
        ordering = ['ordre']
        unique_together = ['demande', 'ordre']
    
    def __str__(self):
        return f"{self.formation.titre} (Demande #{self.demande.id})"
    
    def cout_total(self):
        """Calcule le coût total pour cette ligne"""
        nb_employes = self.demande.employes.count()
        return self.formation.cout_par_personne * nb_employes


class EmployeDemandeFormation(models.Model):
    """
    Relation entre employés et demandes de formation
    
    Explications :
    - Table intermédiaire pour lier les employés aux demandes
    - Permet d'avoir entre 2 et 10 employés par demande
    """
    demande = models.ForeignKey(
        DemandeFormation,
        on_delete=models.CASCADE,
        related_name='employes',
        verbose_name='Demande'
    )
    
    employe = models.ForeignKey(
        Employe,
        on_delete=models.CASCADE,
        related_name='demandes_formation',
        verbose_name='Employé'
    )
    
    date_ajout = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Date d\'ajout'
    )
    
    class Meta:
        verbose_name = 'Employé dans la demande'
        verbose_name_plural = 'Employés dans la demande'
        unique_together = ['demande', 'employe']
    
    def __str__(self):
        return f"{self.employe.get_nom_complet()} - Demande #{self.demande.id}"