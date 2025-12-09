from django.db import models
from django.contrib.auth.models import User


# Create your models here.

class OffredeStage(models.Model):

    # Information de l'entreprise
    organisme = models.CharField(max_length=100)
    contact_nom = models.CharField(max_length=100)
    contact_prenom = models.CharField(max_length=100)
    contact_email = models.EmailField(null=True, blank=True)

    # le contenu de stage
    titre = models.CharField(max_length=255)
    detail = models.TextField()


    date_depot = models.DateTimeField(auto_now_add=True)

    ETAT_CHOICES = [
        ('ATTENTE', 'En attente de validation'),
        ('VALIDEE', 'Validée'),
        ('REFUSEE', 'Refusée'),
        ('CLOTUREE', 'Clôturée'),
    ]
    etat = models.CharField(max_length=10, choices=ETAT_CHOICES, default='ATTENTE')

    # Responsable
    valide_par = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL
    )

    def __str__(self):
        return f"{self.titre} — {self.organisme}"


class Profile(models.Model):
    ROLE_CHOICES = [
        ('ETU', 'Étudiant'),
        ('RESP', 'Responsable de stage'),
        ('ADMIN', 'Administrateur'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"
    

class Candidature(models.Model):
    
    class Meta:
        unique_together = ('offre', 'etudiant')  #la class Meta qui gère l'unicité de la clé étangère

    offre = models.ForeignKey(
        OffredeStage,
        on_delete=models.CASCADE
    )
    etudiant = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='candidatures_etudiant'
    )
    date_candidature = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return f"{self.etudiant.username} → {self.offre.titre}"