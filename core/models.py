from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin

# Les modèles suivants représentent les entités de l_application DroitIA.*
# Chaque modèle est une table dans la base de données, et les attributs des modèles sont les colonnes de ces tables.

class UtilisateurManager(BaseUserManager):
    def create_user(self, email, nom, prenom, mot_de_passe=None):
        if not email:
            raise ValueError("L'adresse e-mail doit être fournie")
        if not mot_de_passe:
            raise ValueError("Le mot de passe doit être fourni")
        email = self.normalize_email(email)
        user = self.model(email=email, nom=nom, prenom=prenom)
        user.set_password(mot_de_passe)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, nom, prenom, mot_de_passe=None):
        user = self.create_user(email, nom, prenom, mot_de_passe)
        user.is_staff = True
        user.is_superuser = True
        user.save(using=self._db)
        return user


class Utilisateur(AbstractBaseUser, PermissionsMixin):

    ROLE_CHOICES = [
        ('admin', 'Administrateur'),
        ('utilisateur', 'Utilisateur'),
    ]

    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='utilisateur')


    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    is_verified = models.BooleanField(default=False)
    email_otp = models.CharField(max_length=6, null=True, blank=True)
    email_otp_created_at = models.DateTimeField(null=True, blank=True)  

    objects = UtilisateurManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['nom', 'prenom']

    def __str__(self):
        return f"{self.prenom} {self.nom}"





class Categorie(models.Model):
    TYPE_CHOICES = [
        ('cas_pratique', 'Cas Pratique'),
        ('document', 'Document'),
    ]
    nom = models.CharField(max_length=100)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)

    def __str__(self):
        return self.nom
    


class CasPratique(models.Model):
    titre = models.CharField(max_length=200)
    enonce = models.TextField()
    correction = models.TextField()
    categorie = models.ForeignKey("Categorie", on_delete=models.CASCADE, related_name="cas_pratiques")
    admin = models.ForeignKey("Utilisateur", on_delete=models.SET_NULL, related_name="cas_crees", null=True, blank=True)
    
    def __str__(self):
        return self.titre
    


class Document(models.Model):
    titre = models.CharField(max_length=200)
    description = models.TextField()

    fichier = models.FileField(upload_to='documents/', null=True, blank=True)
    url_externe = models.URLField(null=True, blank=True)

    categorie = models.ForeignKey("Categorie", on_delete=models.CASCADE, related_name="documents")
    admin = models.ForeignKey("Utilisateur", on_delete=models.SET_NULL, related_name="docs_crees", null=True, blank=True)

    def __str__(self):
        return self.titre

    def get_url(self):
        if self.url_externe:
            return self.url_externe
        elif self.fichier:
            return self.fichier.url
        return ""



class Discussion(models.Model):
    date_debut = models.DateTimeField(auto_now_add=True)
    sujet = models.CharField(max_length=200, blank=True)
    utilisateur = models.ForeignKey("Utilisateur", on_delete=models.CASCADE, related_name="discussions")
    
    def __str__(self):
        return f"Discussion {self.id} - {self.utilisateur.prenom}"
    


class Message(models.Model):
    ROLE_CHOICES = [
        ('utilisateur', 'Utilisateur'),
        ('assistant', 'Assistant'),
    ]

    contenu = models.TextField()
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    date_envoi = models.DateTimeField(auto_now_add=True)
    discussion = models.ForeignKey("Discussion", on_delete=models.CASCADE, related_name="messages")
    utilisateur = models.ForeignKey("Utilisateur", on_delete=models.SET_NULL, null=True, blank=True, related_name="messages")

    def __str__(self):
        return f"{self.role.capitalize()} - {self.date_envoi}"
    


# Model pour le jouranal d'activité du site
class JournalActivite(models.Model):
    ip = models.GenericIPAddressField()
    chemin = models.CharField(max_length=255)  # URL visitée
    utilisateur = models.ForeignKey(
        'Utilisateur', on_delete=models.SET_NULL, null=True, blank=True
    )
    method = models.CharField(max_length=10)
    agent = models.TextField(blank=True)  # Navigateur, etc.
    horodatage = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.ip} - {self.chemin} - {self.horodatage.strftime('%Y-%m-%d %H:%M:%S')}"