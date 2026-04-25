from rest_framework import serializers
from .models import Categorie, CasPratique, Document, Utilisateur, Discussion, Message, JournalActivite

ALLOWED_FILE_TYPES = [
    'application/pdf',
    'application/msword',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
]
MAX_FILE_SIZE_MB = 10


class CategorieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categorie
        fields = '__all__'


class CasPratiqueSerializer(serializers.ModelSerializer):
    class Meta:
        model = CasPratique
        fields = '__all__'


class DocumentSerializer(serializers.ModelSerializer):
    url_finale = serializers.SerializerMethodField()

    class Meta:
        model = Document
        fields = ['id', 'titre', 'description', 'fichier', 'url_externe', 'url_finale', 'categorie', 'admin']

    def get_url_finale(self, obj):
        return obj.get_url()

    # Bug 15 — validation taille et type de fichier
    def validate_fichier(self, value):
        if value:
            if value.size > MAX_FILE_SIZE_MB * 1024 * 1024:
                raise serializers.ValidationError(
                    f"Le fichier ne doit pas dépasser {MAX_FILE_SIZE_MB} MB."
                )
            content_type = getattr(value, 'content_type', '')
            if content_type and content_type not in ALLOWED_FILE_TYPES:
                raise serializers.ValidationError(
                    "Type de fichier non autorisé. Formats acceptés : PDF, DOC, DOCX."
                )
        return value

    def validate(self, data):
        if not data.get('fichier') and not data.get('url_externe'):
            raise serializers.ValidationError("Vous devez fournir soit un fichier, soit une URL externe.")
        return data


class RegisterSerializer(serializers.ModelSerializer):
    # mot de passe obligatoire avec longueur minimale
    mot_de_passe = serializers.CharField(write_only=True, min_length=8, required=True)

    class Meta:
        model = Utilisateur
        fields = ['email', 'nom', 'prenom', 'mot_de_passe']

    def validate_mot_de_passe(self, value):
        if value.isdigit():
            raise serializers.ValidationError("Le mot de passe ne peut pas être entièrement numérique.")
        return value

    
    def create(self, validated_data):
        return Utilisateur.objects.create_user(
            email=validated_data['email'],
            nom=validated_data['nom'],
            prenom=validated_data['prenom'],
            mot_de_passe=validated_data['mot_de_passe'],
        )


class UtilisateurSerializer(serializers.ModelSerializer):
    class Meta:
        model = Utilisateur
        fields = ['email', 'nom', 'prenom', 'role']


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = '__all__'
        read_only_fields = ['discussion', 'utilisateur', 'date_envoi', 'role']



# Les messages sont accessibles via GET /discussions/{id}/messages/
class DiscussionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Discussion
        fields = ['id', 'sujet', 'date_debut', 'utilisateur']
        read_only_fields = ['utilisateur', 'date_debut']


class JournalActiviteSerializer(serializers.ModelSerializer):
    class Meta:
        model = JournalActivite
        fields = '__all__'
