import random
import threading
from django.shortcuts import render
from rest_framework import viewsets, generics, status, filters
from .models import Categorie, CasPratique, Document, Utilisateur, Discussion, Message, JournalActivite
from .serializers import CategorieSerializer, CasPratiqueSerializer, DocumentSerializer, RegisterSerializer, UtilisateurSerializer, DiscussionSerializer, MessageSerializer, JournalActiviteSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import action

from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework import serializers

from django.http import FileResponse, Http404
from django.contrib.auth.tokens import default_token_generator
from django.contrib.sites.shortcuts import get_current_site
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.template.loader import render_to_string
from django.core.mail import send_mail
from .permissions import IsAdminUser, IsAdminOrReadOnly, IsEmailVerified
from django_filters.rest_framework import DjangoFilterBackend
from datetime import datetime, timedelta
from django.utils import timezone
from .utils import generate_otp

"""
les ViewSets Permettent de lister, créer, mettre à jour et supprimer les données.
"""
# ViewSet pour gérer les catégories.
class CategorieViewSet(viewsets.ModelViewSet):

    queryset = Categorie.objects.all()
    serializer_class = CategorieSerializer
    permission_classes = [IsAuthenticated, IsAdminOrReadOnly, IsEmailVerified]
    




# ViewSet pour gérer les caspratiques.
class CasPratiqueViewSet(viewsets.ModelViewSet):
    queryset = CasPratique.objects.all()
    serializer_class = CasPratiqueSerializer
    permission_classes = [IsAuthenticated, IsAdminOrReadOnly, IsEmailVerified]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['categorie']
    search_fields = ['titre', 'description']



# ViewSet pour gérer les documents.
class DocumentViewSet(viewsets.ModelViewSet):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer
    # permission_classes = [IsAuthenticated, IsAdminOrReadOnly, IsEmailVerified]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['categorie']
    search_fields = ['titre', 'description']

    @action(detail=True, methods=['get'], url_path='telecharger')
    def download(self, request, pk=None):
        try:
            document = self.get_object()
            if document.fichier:
                response = FileResponse(document.fichier.open(), as_attachment=True, filename=document.fichier.name)
                return response
            elif document.url_externe:
                raise Http404("Ce document n'est pas disponible en téléchargement.")
            else:
                raise Http404("Aucun fichier ou URL externe disponible pour ce document.")
        except Document.DoesNotExist:
            raise Http404("Document non trouvé.")
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)



# ViewSet pour gérer l'enregistrement des utilisateurs.
class RegisterAPIView(generics.CreateAPIView):
    queryset = Utilisateur.objects.all()
    serializer_class = RegisterSerializer

    def perform_create(self, serializer):
        user = serializer.save()
        otp = generate_otp()
        user.email_otp = otp
        user.email_otp_created_at = timezone.now()
        user.save()

        # send_mail(
        #     subject="Vérification de votre compte",
        #     message=f"Votre code de vérification est : {otp}",
        #     from_email=None,
        #     recipient_list=[user.email],
        # )
        # Envoyer l'email en arrière-plan pour ne pas bloquer le worker
        # def send_email():
        #     try:
        #         send_mail(
        #             subject="Vérification de votre compte",
        #             message=f"Votre code de vérification est : {otp}",
        #             from_email=None,
        #             recipient_list=[user.email],
        #         )
        #     except Exception as e:
        #         print(f"Erreur envoi email: {e}")

        # thread = threading.Thread(target=send_email)
        # thread.daemon = True
        # thread.start()
        def send_email():
            try:
                send_mail(
                    subject="Test PENALINK",
                    message=f"Votre code est : {otp}",
                    from_email=None,
                    recipient_list=[user.email],
                )
                print(f"Email envoyé avec succès à {user.email}")
            except Exception as e:
                print(f"ERREUR EMAIL DÉTAILLÉE: {type(e).__name__}: {e}")

# ViewSet pour vérifier l'email de l'utilisateur.

class VerifyEmailAPIView(APIView):
    def post(self, request):
        email = request.data.get('email')
        otp = request.data.get('code')

        if not email or not otp:
            return Response({"error": "Email et code requis."}, status=400)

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

# ViewSet renvoie otp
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

        # Générer un nouveau code OTP
        otp = str(random.randint(100000, 999999))
        user.email_otp            = otp
        user.email_otp_created_at = timezone.now()
        user.save()

        # Envoyer le nouveau code par email
        send_mail(
            subject="Votre nouveau code de vérification PENALINK",
            message=f"Votre nouveau code de vérification est : {otp}\nCe code est valable 30 minutes.",
            from_email=None,
            recipient_list=[user.email],
        )

        return Response({"message": "Nouveau code envoyé."}, status=200)



# ViewSet pour gérer les utilisateurs connecté.
class MeAPIView(APIView):
    permission_classes = [IsAuthenticated, IsEmailVerified]

    def get(self, request):
        serializer = UtilisateurSerializer(request.user)
        return Response(serializer.data)

# ViewSet pour gérer le mot de passe oublier
# class PasswordResetView(APIView):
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
        current_site = get_current_site(request).domain

        reset_link = f"http://{current_site}/reset-password/{uid}/{token}/"

        send_mail(
            subject="Réinitialisation de votre mot de passe",
            message=f"Cliquez ici pour réinitialiser votre mot de passe : {reset_link}",
            from_email=None,
            recipient_list=[user.email],
        )

        return Response({"message": "Email de réinitialisation envoyé."}, status=status.HTTP_200_OK)
from django.conf import settings

class PasswordResetView(APIView):
    def post(self, request):
        email = request.data.get('email')
        if not email:
            return Response({"error": "Email requis"}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            user = Utilisateur.objects.get(email=email)
        except Utilisateur.DoesNotExist:
            return Response({"error": "Aucun utilisateur avec cet email."}, status=status.HTTP_404_NOT_FOUND)

        token    = default_token_generator.make_token(user)
        uid      = urlsafe_base64_encode(force_bytes(user.pk))
        frontend = settings.FRONTEND_URL

        reset_link = f"{frontend}/auth/reset-password/{uid}/{token}/"

        send_mail(
            subject="Réinitialisation de votre mot de passe",
            message=f"Cliquez ici pour réinitialiser votre mot de passe : {reset_link}",
            from_email=None,
            recipient_list=[user.email],
        )

        return Response({"message": "Email de réinitialisation envoyé."}, status=status.HTTP_200_OK)

#ViewSet confirmer mot de passe pour reinitialisation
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
    

# ViewSet pour gérer les discussions.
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
        
        messages = discussion.messages.all()
        serializer = MessageSerializer(messages, many=True)
        return Response(serializer.data)



# ViewSet pour gérer les messages dans une discussion.
# class MessageViewSet(viewsets.ModelViewSet):
#     serializer_class = MessageSerializer
#     permission_classes = [IsAuthenticated]

#     def get_queryset(self):
#         return Message.objects.filter(discussion__utilisateur=self.request.user)

#     def perform_create(self, serializer):
#         discussion_id = self.request.data.get('discussion')
#         try:
#             discussion = Discussion.objects.get(id=discussion_id, utilisateur=self.request.user)
#             serializer.save(discussion=discussion, utilisateur=self.request.user)
#         except Discussion.DoesNotExist:
#             raise Http404("Discussion non trouvée ou vous n'avez pas accès à cette discussion.")

    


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

        # Création du message utilisateur
        serializer.save(
            discussion=discussion,
            utilisateur=self.request.user,
            role='utilisateur'
        )

# Sauvegarde message assistant
class AssistantMessageView(APIView):
    permission_classes = [IsAuthenticated, IsEmailVerified]

    def post(self, request):
        contenu      = request.data.get('contenu')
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
            role='assistant'    
        )

        serializer = MessageSerializer(message)
        return Response(serializer.data, status=201)



class JournalActiviteViewSet(viewsets.ModelViewSet):
    queryset = JournalActivite.objects.all().order_by('-horodatage')
    serializer_class = JournalActiviteSerializer
    permission_class = [IsAuthenticated, IsAdminUser]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    search_fields = ['ip', 'chemin', 'utilisateur__email']  
    filterset_fields = ['ip', 'chemin', 'utilisateur']       


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        
        # Vérifier si le compte est vérifié
        if not self.user.is_verified:
            raise serializers.ValidationError(
                {"detail": "Votre compte n'est pas vérifié. Vérifiez votre email."}
            )
        
        return data

class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer