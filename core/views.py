import random
import re
import threading

import requests
from rest_framework import viewsets, generics, status, filters
from .models import Categorie, CasPratique, Document, Utilisateur, Discussion, Message, JournalActivite
from .serializers import (
    CategorieSerializer, CasPratiqueSerializer, DocumentSerializer,
    RegisterSerializer, UtilisateurSerializer, DiscussionSerializer,
    MessageSerializer, JournalActiviteSerializer,
)
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import action

from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework import serializers

from django.http import FileResponse, Http404
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from .permissions import IsAdminUser, IsAdminOrReadOnly, IsEmailVerified
from django_filters.rest_framework import DjangoFilterBackend
from datetime import timedelta
from django.utils import timezone
from .utils import generate_otp
from django.conf import settings

# Délai minimal entre deux demandes d'OTP 
OTP_RESEND_COOLDOWN_SECONDS = 60


def send_email_async(subject, message, recipient_list, from_email=None):
    def _send():
        brevo_key = getattr(settings, 'BREVO_API_KEY', None)
        if brevo_key:
            # Prod : envoi via Brevo API
            try:
                response = requests.post(
                    "https://api.brevo.com/v3/smtp/email",
                    headers={
                        "api-key": brevo_key,
                        "Content-Type": "application/json",
                    },
                    json={
                        "sender": {"name": "PENALINK", "email": "penalink.jjm@gmail.com"},
                        "to": [{"email": r} for r in recipient_list],
                        "subject": subject,
                        "textContent": message,
                    },
                    timeout=10,
                )
                print(f"[EMAIL] Status {response.status_code}")
            except Exception as e:
                print(f"[EMAIL] Erreur Brevo : {e}")
        else:
            # Local : Django console backend (affiche dans le terminal)
            from django.core.mail import send_mail as django_send_mail
            try:
                django_send_mail(
                    subject=subject,
                    message=message,
                    from_email="penalink.jjm@gmail.com",
                    recipient_list=recipient_list,
                    fail_silently=False,
                )
            except Exception as e:
                print(f"[EMAIL] Erreur locale : {e}")

    thread = threading.Thread(target=_send)
    thread.daemon = False
    thread.start()


# ViewSet pour gérer les catégories.
class CategorieViewSet(viewsets.ModelViewSet):
    queryset = Categorie.objects.all()
    serializer_class = CategorieSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsAdminOrReadOnly]


# ViewSet pour gérer les cas pratiques.
class CasPratiqueViewSet(viewsets.ModelViewSet):
    queryset = CasPratique.objects.all()
    serializer_class = CasPratiqueSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['categorie']
    search_fields = ['titre', 'enonce']  # Bug 7 — 'description' n'existe pas sur CasPratique


# ViewSet pour gérer les documents.
class DocumentViewSet(viewsets.ModelViewSet):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['categorie']
    search_fields = ['titre', 'description']

    @action(detail=True, methods=['get'], url_path='telecharger', permission_classes=[IsAuthenticated])
    def download(self, request, pk=None):
        try:
            document = self.get_object()
            if document.fichier:
                return FileResponse(
                    document.fichier.open(),
                    as_attachment=True,
                    filename=document.fichier.name,
                )
            elif document.url_externe:
                raise Http404("Ce document n'est pas disponible en téléchargement.")
            else:
                raise Http404("Aucun fichier ou URL externe disponible pour ce document.")
        except Document.DoesNotExist:
            raise Http404("Document non trouvé.")
        except Http404:
            raise
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


# ViewSet pour l'enregistrement des utilisateurs.
class RegisterAPIView(generics.CreateAPIView):
    queryset = Utilisateur.objects.all()
    serializer_class = RegisterSerializer

    def perform_create(self, serializer):
        user = serializer.save()
        otp = generate_otp()
        user.email_otp = otp
        user.email_otp_created_at = timezone.now()
        user.save()

        send_email_async(
            subject="Vérification de votre compte",
            message=f"Votre code de vérification est : {otp}",
            recipient_list=[user.email],
        )


# ViewSet pour vérifier l'email de l'utilisateur.
class VerifyEmailAPIView(APIView):
    def post(self, request):
        email = request.data.get('email')
        otp = request.data.get('code')

        if not email or not otp:
            return Response({"error": "Email et code requis."}, status=400)

        # Bug 13 — validation format OTP (6 chiffres exactement)
        if not re.match(r'^\d{6}$', str(otp)):
            return Response({"error": "Le code doit être composé de 6 chiffres."}, status=400)

        try:
            user = Utilisateur.objects.get(email=email)
        except Utilisateur.DoesNotExist:
            return Response({"error": "Utilisateur non trouvé."}, status=404)

        if user.is_verified:
            return Response({"message": "Compte déjà vérifié."})

        if user.email_otp != otp:
            return Response({"error": "Code incorrect."}, status=400)

        if timezone.now() > user.email_otp_created_at + timedelta(minutes=30):
            return Response({"error": "Code expiré."}, status=400)

        user.is_verified = True
        user.email_otp = None
        user.email_otp_created_at = None
        user.save()

        return Response({"message": "Email vérifié avec succès."}, status=200)


# ViewSet renvoi OTP.
class ResendOTPView(APIView):
    def post(self, request):
        email = request.data.get('email')
        if not email:
            return Response({"error": "Email requis."}, status=400)

        try:
            user = Utilisateur.objects.get(email=email)
        except Utilisateur.DoesNotExist:
            return Response({"error": "Utilisateur non trouvé."}, status=404)

        if user.is_verified:
            return Response({"error": "Compte déjà vérifié."}, status=400)

        # Bug 12 — rate limiting : un renvoi maximum par minute
        if user.email_otp_created_at:
            elapsed = (timezone.now() - user.email_otp_created_at).total_seconds()
            if elapsed < OTP_RESEND_COOLDOWN_SECONDS:
                wait = int(OTP_RESEND_COOLDOWN_SECONDS - elapsed)
                return Response(
                    {"error": f"Veuillez attendre {wait} seconde(s) avant de redemander un code."},
                    status=429,
                )

        otp = str(random.randint(100000, 999999))
        user.email_otp = otp
        user.email_otp_created_at = timezone.now()
        user.save()

        send_email_async(
            subject="Votre nouveau code de vérification PENALINK",
            message=f"Votre nouveau code de vérification est : {otp}\nCe code est valable 30 minutes.",
            recipient_list=[user.email],
        )

        return Response({"message": "Nouveau code envoyé."}, status=200)


# ViewSet pour l'utilisateur connecté.
class MeAPIView(APIView):
    permission_classes = [IsAuthenticated, IsEmailVerified]

    def get(self, request):
        serializer = UtilisateurSerializer(request.user)
        return Response(serializer.data)


# ViewSet pour le mot de passe oublié.
class PasswordResetView(APIView):
    def post(self, request):
        email = request.data.get('email')
        if not email:
            return Response({"error": "Email requis"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = Utilisateur.objects.get(email=email)
        except Utilisateur.DoesNotExist:
            return Response({"error": "Aucun utilisateur avec cet email."}, status=status.HTTP_404_NOT_FOUND)

        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        reset_link = f"{settings.FRONTEND_URL}/auth/reset-password/{uid}/{token}/"

        send_email_async(
            subject="Réinitialisation de votre mot de passe",
            message=f"Cliquez ici pour réinitialiser votre mot de passe : {reset_link}",
            recipient_list=[user.email],
        )

        return Response({"message": "Email de réinitialisation envoyé."}, status=status.HTTP_200_OK)


# ViewSet confirmer la réinitialisation du mot de passe.
class PasswordResetConfirmView(APIView):
    def post(self, request, uidb64, token):
        mot_de_passe = request.data.get('mot_de_passe')
        if not mot_de_passe:
            return Response({"error": "Mot de passe requis"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = Utilisateur.objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, Utilisateur.DoesNotExist):
            return Response({"error": "Lien invalide."}, status=status.HTTP_400_BAD_REQUEST)

        if not default_token_generator.check_token(user, token):
            return Response({"error": "Lien invalide ou expiré."}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(mot_de_passe)
        user.save()
        return Response({"message": "Mot de passe réinitialisé avec succès."}, status=status.HTTP_200_OK)


# ViewSet pour les discussions.
class DiscussionViewSet(viewsets.ModelViewSet):
    serializer_class = DiscussionSerializer
    permission_classes = [IsAuthenticated, IsEmailVerified]

    def get_queryset(self):
        return Discussion.objects.filter(utilisateur=self.request.user)

    def perform_create(self, serializer):
        serializer.save(utilisateur=self.request.user)

    @action(detail=True, methods=['get'])
    def messages(self, request, pk=None):
        try:
            discussion = self.get_queryset().get(pk=pk)
        except Discussion.DoesNotExist:
            raise Http404("Discussion non trouvée")

        msgs = discussion.messages.all()
        serializer = MessageSerializer(msgs, many=True)
        return Response(serializer.data)


# ViewSet pour les messages dans une discussion.
class MessageViewSet(viewsets.ModelViewSet):
    serializer_class = MessageSerializer
    permission_classes = [IsAuthenticated, IsEmailVerified]

    def get_queryset(self):
        return Message.objects.filter(discussion__utilisateur=self.request.user)

    def perform_create(self, serializer):
        discussion_id = self.request.data.get('discussion')
        try:
            discussion = Discussion.objects.get(id=discussion_id, utilisateur=self.request.user)
        except Discussion.DoesNotExist:
            raise Http404("Discussion non trouvée ou accès refusé.")

        serializer.save(
            discussion=discussion,
            utilisateur=self.request.user,
            role='utilisateur',
        )


# Sauvegarde message assistant.
class AssistantMessageView(APIView):
    permission_classes = [IsAuthenticated, IsEmailVerified]

    def post(self, request):
        contenu = request.data.get('contenu')
        discussion_id = request.data.get('discussion')

        if not contenu or not discussion_id:
            return Response({"error": "Contenu et discussion requis."}, status=400)

        try:
            discussion = Discussion.objects.get(id=discussion_id, utilisateur=request.user)
        except Discussion.DoesNotExist:
            return Response({"error": "Discussion introuvable."}, status=404)

        message = Message.objects.create(
            contenu=contenu,
            discussion=discussion,
            utilisateur=None,
            role='assistant',
        )

        return Response(MessageSerializer(message).data, status=201)


class JournalActiviteViewSet(viewsets.ModelViewSet):
    queryset = JournalActivite.objects.all().order_by('-horodatage')
    serializer_class = JournalActiviteSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]  # Bug 1 — permission_class → permission_classes
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    search_fields = ['ip', 'chemin', 'utilisateur__email']
    filterset_fields = ['ip', 'chemin', 'utilisateur']


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)

        if not self.user.is_verified:
            raise serializers.ValidationError(
                {"detail": "Votre compte n'est pas vérifié. Vérifiez votre email."}
            )

        return data


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer
