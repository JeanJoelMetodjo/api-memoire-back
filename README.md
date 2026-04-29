# PENALINK - Backend API

Projet réalisé dans le cadre de mon mémoire de fin d'études. C'est une API REST développée avec Django et DRF qui sert de backend à la plateforme PENALINK.

## C'est quoi PENALINK ?

PENALINK est une plateforme qui permet aux utilisateurs de consulter des documents et des cas pratiques classés par catégories, de démarrer des discussions avec un assistant, et aux admins de gérer tout le contenu. Il y a aussi un journal d'activité qui enregistre les actions sur la plateforme.

## Stack utilisée

- Python 3.11
- Django 4.2
- Django REST Framework
- JWT pour l'authentification (SimpleJWT)
- PostgreSQL
- Gunicorn pour la prod

## Installation en local

Cloner le projet et créer un environnement virtuel :

```bash
git clone https://github.com/JeanJoelMetodjo/api-memoire-back.git
cd api-memoire-back

python -m venv env
env\Scripts\activate  # Windows
# source env/bin/activate  # Linux/Mac

pip install -r requirements.txt
```

Créer un fichier `.env` à la racine avec les variables suivantes :

```
SECRET_KEY=ta_clé_secrète
DEBUG=True
DATABASE_URL=postgres://user:password@localhost:5432/penalink
```

Appliquer les migrations et lancer le serveur :

```bash
python manage.py migrate
python manage.py runserver
```

## Structure du projet

```
PENALINK/
├── backend/        # settings, urls, wsgi
├── core/           # toute la logique métier (models, views, serializers...)
├── manage.py
├── requirements.txt
└── Procfile        # pour le déploiement
```

## Ce que fait l'API

- Inscription / connexion avec vérification par OTP par mail
- Gestion des utilisateurs (admin et utilisateur classique)
- CRUD sur les documents et cas pratiques
- Système de discussions et messages
- Journal d'activité (IP, route, méthode HTTP, etc.)
- Documentation auto générée avec drf-yasg accessible sur `/swagger/`

## Déploiement

Le projet est configuré pour être déployé sur Render. Le fichier `build.sh` s'occupe des migrations et de la collecte des fichiers statiques.

---

*Projet étudiant — mémoire de fin d'études*
