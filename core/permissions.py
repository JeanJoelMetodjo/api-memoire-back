from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsAdminUser(BasePermission):
    """
    Permission Pour vérifier si l'utilisateur est un administrateur.
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'admin'
    


class IsAdminOrReadOnly(BasePermission):
    """
    Les utilisateurs authentifiés peuvent lire.
    Seuls les admins peuvent modifier.
    """
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:  
            return request.user.is_authenticated
        return request.user.is_authenticated and request.user.role == 'admin'


class IsEmailVerified(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_verified