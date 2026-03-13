# PENALINK

Projet Django pour la gestion d'une application (API REST) (Nom provisoire : PENALINK).

## 🧩 Description
Ce dépôt contient une application Django avec une API (probablement basée sur Django REST Framework) et des éléments métiers autour des utilisateurs, documents, journaux d'activité, etc.

## 🚀 Prérequis
- Python 3.11
- Virtualenv (recommandé) ou tout autre environnement virtuel Python

## 🧰 Installation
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

## ⚙️ Configuration
- Copiez (si nécessaire) et adaptez les paramètres de configuration du projet :

```bash
# Exemple si vous avez un fichier d'exemple (non fourni)
# cp backend/settings_example.py backend/settings.py
```

- Vérifiez que les variables d'environnement et la base de données sont configurées.

## 🏁 Exécution du projet
Lancer le serveur de développement :

```bash
python manage.py runserver
```

Accédez ensuite à : http://127.0.0.1:8000

## 🧪 Tests
Exécutez les tests avec :

```bash
python manage.py test
```

## 🔧 Structure du projet
- `backend/` : configuration Django (settings, urls, wsgi, asgi)
- `core/` : application principale (modèles, vues, serializers, permissions, etc.)

## 📄 Notes
- Adaptez les paramètres de la base de données dans `backend/settings.py`.
- Si vous utilisez Docker ou d'autres services (Redis, etc.), configurez-les selon vos besoins.

---

*README généré automatiquement. N'hésitez pas à le compléter avec des informations spécifiques au projet.*
