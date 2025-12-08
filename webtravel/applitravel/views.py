from django.shortcuts import render
from .forms import OffredeStageForm


# Create your views here.

def home(request):
    return render(request, 'applitravel/home.html')

def nouvelle_offre(request):     #Formulaire public pour qu'une entreprise dépose une offre de stage.
    if request.method == 'POST':
        form = OffredeStageForm(request.POST)
        if form.is_valid():
            form.save()              # état = ATTENTE par défaut
            return render(request, 'applitravel/offre_enregistree.html')
    else:
        form = OffredeStageForm()

    return render(request, 'applitravel/nouvelle_offre.html', {'form': form})