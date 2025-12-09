from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q, Count

from .models import OffredeStage, Candidature
from .forms import OffredeStageForm  
from django.contrib import messages
from django.utils import timezone
from django.contrib.auth.models import User

import json
from datetime import timedelta

# Create your views here.

def home(request):
    return render(request, 'applitravel/home.html')

def nouvelle_offre(request):    #Formulaire public pour qu'une entreprise dépose une offre de stage.
    if request.user.is_authenticated:
        return redirect('home')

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

@login_required
def etu_offres_valides(request):
    """Liste des offres validées, encore ouvertes (VALIDEE)."""
    if not user_has_role(request.user, 'ETU'):
        raise PermissionDenied

    q = request.GET.get('q', '').strip()

    offres = OffredeStage.objects.filter(etat='VALIDEE')

    if q:
        offres = offres.filter(
            Q(titre__icontains=q) |
            Q(organisme__icontains=q)
        )

    context = {
        'offres': offres,
        'q': q,
    }
    return render(request, 'applitravel/etu_offres_valides.html', context)


@login_required
def etu_offre_detail(request, pk):
    """Détail d'une offre validée pour un étudiant."""
    if not user_has_role(request.user, 'ETU'):
        raise PermissionDenied

    offre = get_object_or_404(OffredeStage, pk=pk)

    # deja candidater?
    deja_candidature = Candidature.objects.filter(
        offre=offre,
        etudiant=request.user
    ).exists()

    # nb candidats
    nb_candidats = Candidature.objects.filter(offre=offre).count()

    message = request.GET.get('msg', '')
    msg_type = request.GET.get('type', '')  # success / error

    context = {
        'offre': offre,
        'deja_candidature': deja_candidature,
        'nb_candidats': nb_candidats,
        'message': message,
        'msg_type': msg_type,
    }
    return render(request, 'applitravel/etu_offre_detail.html', context)


@login_required
def etu_candidater(request, pk):
    """Un étudiant postule à une offre."""
    if not user_has_role(request.user, 'ETU'):
        raise PermissionDenied

    offre = get_object_or_404(OffredeStage, pk=pk)

    # Seules les post d'offres à validee sont autorisées
    if offre.etat != 'VALIDEE':
        return redirect('etu_offre_detail', pk=offre.pk)

    if Candidature.objects.filter(offre=offre, etudiant=request.user).exists():
        return redirect(f"/etu/offres/{offre.pk}/?msg=Vous avez déjà candidaté à cette offre.&type=error")

    nb_candidats = Candidature.objects.filter(offre=offre).count()

    # Atteindre le plafond de 5 personnes?
    if nb_candidats >= 5:
        # par default clôturée
        if offre.etat != 'CLOTUREE':
            offre.etat = 'CLOTUREE'
            offre.save()
        return redirect(f"/etu/offres/{offre.pk}/?msg=Le nombre maximal de candidatures (5) est atteint pour cette offre.&type=error")

    # creer candidature
    Candidature.objects.create(
        offre=offre,
        etudiant=request.user,
    )

    # Nombre de personnes après la création + 1
    nb_candidats += 1
    if nb_candidats >= 5:
        offre.etat = 'CLOTUREE'
        offre.save()

    return redirect(f"/etu/offres/{offre.pk}/?msg=Votre candidature a été enregistrée.&type=success")


@login_required
def etu_mes_candidatures(request):
    """Liste des candidatures de l'étudiant connecté."""
    if not user_has_role(request.user, 'ETU'):
        raise PermissionDenied

    candidatures = Candidature.objects.filter(
        etudiant=request.user
    ).select_related('offre').order_by('-date_candidature')

    return render(request, 'applitravel/etu_mes_candidatures.html', {
        'candidatures': candidatures
    })

@login_required
def admin_offres_list(request):
    """Liste de toutes les offres (pour ADMIN), avec recherche / filtre."""
    if not user_has_role(request.user, 'ADMIN'):
        raise PermissionDenied

    q = request.GET.get('q', '').strip()
    etat = request.GET.get('etat', '').strip()

    offres = OffredeStage.objects.all().select_related('valide_par').order_by('-date_depot')

    if q:
        offres = offres.filter(
            Q(titre__icontains=q) |
            Q(organisme__icontains=q)
        )

    if etat:
        offres = offres.filter(etat=etat)

    context = {
        'offres': offres,
        'q': q,
        'etat': etat,
        'etat_choices': OffredeStage.ETAT_CHOICES,
    }
    return render(request, 'applitravel/admin_offres_list.html', context)


@login_required
def admin_offre_detail(request, pk):
    """Détail d'une offre + possibilité de changer son état (ADMIN)."""
    if not user_has_role(request.user, 'ADMIN'):
        raise PermissionDenied

    offre = get_object_or_404(OffredeStage, pk=pk)

    if request.method == 'POST':
        nouvel_etat = request.POST.get('etat')
        codes_valides = [code for code, _ in OffredeStage.ETAT_CHOICES]

        if nouvel_etat in codes_valides:
            offre.etat = nouvel_etat
            offre.valide_par = request.user
            offre.save()

        return redirect('admin_offres_list')

    return render(request, 'applitravel/admin_offre_detail.html', {
        'offre': offre,
        'etat_choices': OffredeStage.ETAT_CHOICES,
    })


@login_required
def admin_dashboard(request):
    if not user_has_role(request.user, 'ADMIN'):
        raise PermissionDenied

    # 1. Stats des offres (inchangé)
    etat_qs = OffredeStage.objects.values('etat').annotate(total=Count('id'))
    etat_label_map = dict(OffredeStage.ETAT_CHOICES)
    etat_labels = [etat_label_map.get(row['etat'], row['etat']) for row in etat_qs]
    etat_data = [row['total'] for row in etat_qs]

    # 2. Stats temporelles : Correction pour 12 MOIS (365 jours)
    now = timezone.now()
    one_year_ago = now - timedelta(days=365) # <--- Correction ici (était 180)

    from django.db.models.functions import TruncMonth
    cand_qs = (
        Candidature.objects
        .filter(date_candidature__gte=one_year_ago)
        .annotate(mois=TruncMonth('date_candidature'))
        .values('mois')
        .annotate(total=Count('id'))
        .order_by('mois')
    )
    
    mois_labels = [row['mois'].strftime('%m/%Y') for row in cand_qs]
    mois_data = [row['total'] for row in cand_qs]

    # 3. NOUVEAU : Top 5 des étudiants par nombre de candidatures (Demandé par le PDF)
    top_etudiants = (
        User.objects
        .filter(profile__role='ETU')
        .annotate(nb_candidatures=Count('candidatures_etudiant')) # Utilise le related_name défini dans le modèle
        .order_by('-nb_candidatures')[:5]
    )

    context = {
        'etat_labels_json': json.dumps(etat_labels),
        'etat_data_json': json.dumps(etat_data),
        'mois_labels_json': json.dumps(mois_labels),
        'mois_data_json': json.dumps(mois_data),
        'total_offres': OffredeStage.objects.count(),
        'total_candidatures': Candidature.objects.count(),
        'top_etudiants': top_etudiants, # <--- On passe la nouvelle liste au template
    }
    return render(request, 'applitravel/admin_dashboard.html', context)