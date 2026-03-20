from rest_framework import serializers
from .models import Categorie, CasPratique, Document, Utilisateur, Discussion, Message, JournalActivite

# le serializer est utilisé pour convertir les instances de modèles en formats JSON ou XML, et vice versa.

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
        
    def validate(self, data):
        fichier = data.get('fichier')
        url_externe = data.get('url_externe')

        if not fichier and not url_externe:
            raise serializers.ValidationError("Vous devez fournir soit un fichier, soit une URL externe.")
            
        return data

class RegisterSerializer(serializers.ModelSerializer):
    mot_de_passe = serializers.CharField(write_only=True)

    class Meta:
        model = Utilisateur
        fields = ['email', 'nom', 'prenom', 'mot_de_passe']

    def create(self, validated_date):
        return Utilisateur.objects.create_user(
            email=validated_date['email'],
            nom=validated_date['nom'],
            prenom=validated_date['prenom'],
            mot_de_passe=validated_date['mot_de_passe']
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


class DiscussionSerializer(serializers.ModelSerializer):
    messages = MessageSerializer(many=True, read_only=True)

    class Meta:
        model = Discussion
        fields = '__all__'
        read_only_fields = ['utilisateur', 'date_debut']


class JournalActiviteSerializer(serializers.ModelSerializer):
    class Meta:
        model = JournalActivite
        fields = "__all__"
        