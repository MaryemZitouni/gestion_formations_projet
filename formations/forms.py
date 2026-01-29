
from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError
from .models import (
    Utilisateur, Formation, Employe, 
    DemandeFormation, LigneFormation, EmployeDemandeFormation
)


class LoginForm(AuthenticationForm):
    """
    Formulaire de connexion personnalisé
    
    Explications :
    - Hérite de AuthenticationForm (formulaire Django de base)
    - Personnalise l'apparence avec des classes CSS Bootstrap
    """
    username = forms.CharField(
        label='Nom d\'utilisateur',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nom d\'utilisateur',
            'autofocus': True
        })
    )
    
    password = forms.CharField(
        label='Mot de passe',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Mot de passe'
        })
    )


class FormationForm(forms.ModelForm):
    """
    Formulaire pour créer/modifier une formation
    
    Explications :
    - ModelForm : crée automatiquement un formulaire depuis le modèle
    - Meta.fields : liste des champs à afficher
    - widgets : personnalise l'apparence de chaque champ
    """
    class Meta:
        model = Formation
        fields = [
            'titre', 'description', 'organisme', 'duree_jours',
            'cout_par_personne', 'budget_min', 'budget_max',
            'nb_participants_min', 'nb_participants_max', 'active'
        ]
        widgets = {
            'titre': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'organisme': forms.TextInput(attrs={'class': 'form-control'}),
            'duree_jours': forms.NumberInput(attrs={'class': 'form-control'}),
            'cout_par_personne': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'budget_min': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'budget_max': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'nb_participants_min': forms.NumberInput(attrs={'class': 'form-control'}),
            'nb_participants_max': forms.NumberInput(attrs={'class': 'form-control'}),
            'active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class EmployeForm(forms.ModelForm):
    """
    Formulaire pour créer/modifier un employé
    """
    class Meta:
        model = Employe
        fields = ['matricule', 'nom', 'prenom', 'email', 'direction', 'poste']
        widgets = {
            'matricule': forms.TextInput(attrs={'class': 'form-control'}),
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'direction': forms.TextInput(attrs={'class': 'form-control'}),
            'poste': forms.TextInput(attrs={'class': 'form-control'}),
        }


class DemandeFormationForm(forms.ModelForm):
    """
    Formulaire de base pour une demande de formation
    """
    class Meta:
        model = DemandeFormation
        fields = []  # Pas de champs directs, tout se passe via les relations


class SelectionFormationsForm(forms.Form):
    """
    Formulaire pour sélectionner les formations (max 3)
    
    Explications :
    - Form (pas ModelForm) : formulaire personnalisé
    - formation_1, formation_2, formation_3 : champs de sélection
    - required=False pour formation_2 et formation_3 : optionnels
    """
    formation_1 = forms.ModelChoiceField(
        queryset=Formation.objects.filter(active=True),
        required=True,
        label='Formation 1',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    formation_2 = forms.ModelChoiceField(
        queryset=Formation.objects.filter(active=True),
        required=False,
        label='Formation 2 (optionnelle)',
        widget=forms.Select(attrs={'class': 'form-control'}),
        empty_label='-- Sélectionner une formation --'
    )
    
    formation_3 = forms.ModelChoiceField(
        queryset=Formation.objects.filter(active=True),
        required=False,
        label='Formation 3 (optionnelle)',
        widget=forms.Select(attrs={'class': 'form-control'}),
        empty_label='-- Sélectionner une formation --'
    )
    
    def clean(self):
        """
        Validation personnalisée du formulaire
        
        Explications :
        - Vérifie qu'on n'a pas sélectionné la même formation plusieurs fois
        """
        cleaned_data = super().clean()
        
        formations = []
        for i in range(1, 4):
            formation = cleaned_data.get(f'formation_{i}')
            if formation:
                formations.append(formation)
        
        # Vérifier qu'il n'y a pas de doublons
        if len(formations) != len(set(formations)):
            raise ValidationError('Vous ne pouvez pas sélectionner la même formation plusieurs fois.')
        
        return cleaned_data


class SelectionEmployesForm(forms.Form):
    employes = forms.ModelMultipleChoiceField(
        queryset=Employe.objects.none(),  # Sera filtré dynamiquement
        widget=forms.CheckboxSelectMultiple,
        label="Sélectionnez les employés (entre 2 et 10)"
    )
    
    def __init__(self, *args, **kwargs):
        direction = kwargs.pop('direction', None)
        super().__init__(*args, **kwargs)
        if direction:
            # Filtrage automatique par direction
            self.fields['employes'].queryset = Employe.objects.filter(
                direction=direction
            ).order_by('nom', 'prenom')
    
    def clean_employes(self):
        """
        Validation du nombre d'employés
        """
        employes = self.cleaned_data.get('employes')
        
        if not employes:
            raise ValidationError('Vous devez sélectionner au moins 2 employés.')
        
        if len(employes) < 2:
            raise ValidationError('Vous devez sélectionner au moins 2 employés.')
        
        if len(employes) > 10:
            raise ValidationError('Vous ne pouvez pas sélectionner plus de 10 employés.')
        
        return employes


class CommentaireResponsableForm(forms.ModelForm):
    """
    Formulaire pour que le responsable ajoute un commentaire
    """
    class Meta:
        model = DemandeFormation
        fields = ['commentaire_responsable', 'statut']
        widgets = {
            'commentaire_responsable': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Ajouter un commentaire...'
            }),
            'statut': forms.Select(attrs={'class': 'form-control'}),
        }
        labels = {
            'commentaire_responsable': 'Commentaire',
            'statut': 'Statut de la demande'
        }