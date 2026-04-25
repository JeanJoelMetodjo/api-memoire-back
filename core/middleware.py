from .models import JournalActivite
from django.utils.deprecation import MiddlewareMixin

# Chemins et méthodes exclus du journal pour éviter la pollution
_EXCLUDED_PREFIXES = ('/admin/', '/static/', '/media/', '/swagger', '/redoc', '/favicon')
_EXCLUDED_METHODS = frozenset(('OPTIONS', 'HEAD'))


class JournalActiviteMiddleware(MiddlewareMixin):
    def process_request(self, request):
        if request.method in _EXCLUDED_METHODS:
            return
        if any(request.path.startswith(p) for p in _EXCLUDED_PREFIXES):
            return

        user = request.user if request.user.is_authenticated else None

        JournalActivite.objects.create(
            ip=request.META.get('REMOTE_ADDR'),
            chemin=request.path,
            utilisateur=user,
            method=request.method,
            agent=request.META.get('HTTP_USER_AGENT', ''),
        )
