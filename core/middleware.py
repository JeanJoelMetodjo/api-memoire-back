from .models import JournalActivite
from django.utils.deprecation import MiddlewareMixin

class JournalActiviteMiddleware(MiddlewareMixin):
    def process_request(self, request):
        ip = request.META.get('REMOTE_ADDR')
        chemin = request.path
        method = request.method
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        user = request.user if request.user.is_authenticated else None

        if not chemin.startswith('/admin/') and not chemin.startswith('/static/'):
            JournalActivite.objects.create(
                ip=ip,
                chemin=chemin,
                utilisateur=user,
                method=method,
                agent=user_agent,
            )
