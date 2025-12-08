from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q

from .models import OffredeStage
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

def user_has_role(user, role_code):
    return hasattr(user, 'profile') and user.profile.role == role_code


@login_required
def resp_offres_attente(request):
    """Liste des offres en attente de validation (pour RESPONSABLE)."""
    if not user_has_role(request.user, 'RESP'):
        raise PermissionDenied

    q = request.GET.get('q', '').strip()

    offres = OffredeStage.objects.filter(etat='ATTENTE')

    if q:
        offres = offres.filter(
            Q(titre__icontains=q) |
            Q(organisme__icontains=q)
        )

    context = {
        'offres': offres,
        'q': q,
    }
    return render(request, 'applitravel/resp_offres_attente.html', context)


@login_required
def resp_offre_detail(request, pk):
    """Détail d'une offre + actions Valider / Refuser (pour RESPONSABLE)."""
    if not user_has_role(request.user, 'RESP'):
        raise PermissionDenied

    offre = get_object_or_404(OffredeStage, pk=pk)

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'valider':
            offre.etat = 'VALIDEE'
            offre.valide_par = request.user
            offre.save()
        elif action == 'refuser':
            offre.etat = 'REFUSEE'
            offre.valide_par = request.user
            offre.save()

        return redirect('resp_offres_attente')

    return render(request, 'applitravel/resp_offre_detail.html', {'offre': offre})