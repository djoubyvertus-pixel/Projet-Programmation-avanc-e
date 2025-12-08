from django import forms
from .models import OffredeStage


class OffredeStageForm(forms.ModelForm):
    class Meta:
        model = OffredeStage
        fields = [
            'organisme',
            'contact_nom',
            'contact_prenom',
            'contact_email',
            'titre',
            'detail',
        ]
        labels = {
            'organisme': "Organisme",
            'contact_nom': "Nom du contact",
            'contact_prenom': "Prénom du contact",
            'titre': "Titre du stage",
            'detail': "Description détaillée",
        }
        widgets = {
            'detail': forms.Textarea(attrs={'rows': 4}),
        }
