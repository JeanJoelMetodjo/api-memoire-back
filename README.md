# PENALINK

Projet Django pour la gestion d'une application (API REST) (Nom provisoire : PENALINK).

##  Description
Ce dépôt contient une application Django avec une API basée sur Django REST Framework et des éléments métiers autour des utilisateurs, documents, journaux d'activité, etc.

##  Prérequis
- Python 3.11
- Virtualenv (recommandé) ou tout autre environnement virtuel Python

##  Installation
1. Créez et activez un environnement virtuel :

```bash
python -m venv env
# Windows
env\Scripts\activate
# macOS / Linux
source env/bin/activate
```

2. Installez les dépendances :

```bash
pip install -r requirements.txt
```

##  Configuration
- Copiez (si nécessaire) et adaptez les paramètres de configuration du projet :



- Vérifiez que les variables d'environnement et la base de données sont configurées.

##  Exécution du projet
Lancer le serveur de développement :

```bash
python manage.py runserver
```

Accédez ensuite à : http://127.0.0.1:8000



##  Structure du projet
- `backend/` : configuration Django (settings, urls, wsgi, asgi)
- `core/` : application principale (modèles, vues, serializers, permissions, etc.)

##  Notes
- Adaptez les paramètres de la base de données dans `backend/settings.py`.

