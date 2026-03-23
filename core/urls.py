from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CategorieViewSet, CasPratiqueViewSet, DocumentViewSet,
    RegisterAPIView, MeAPIView, PasswordResetView, PasswordResetConfirmView,
    DiscussionViewSet, MessageViewSet, JournalActiviteViewSet,
    VerifyEmailAPIView, ResendOTPView, AssistantMessageView, CustomTokenObtainPairView
)
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

router = DefaultRouter()
router.register(r'categories',      CategorieViewSet)
router.register(r'caspratiques',    CasPratiqueViewSet)
router.register(r'documents',       DocumentViewSet)
router.register(r'discussions',     DiscussionViewSet,    basename='discussion')
router.register(r'messages',        MessageViewSet,       basename='message')
router.register(r'journal-activite', JournalActiviteViewSet, basename='journalactivite')

urlpatterns = [
    # Routes spécifiques AVANT le router
    path('messages/assistant/',                          AssistantMessageView.as_view(),      name='assistant-message'),
    path('register/',                                    RegisterAPIView.as_view(),            name='register'),
    path('login/',                                       CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
   # path('login/',                                      TokenObtainPairView.as_view(),        name='token_obtain_pair'),
    path('refresh/',                                     TokenRefreshView.as_view(),           name='token_refresh'),
    path('me/',                                          MeAPIView.as_view(),                  name='me'),
    path('password-reset/',                              PasswordResetView.as_view(),          name='password_reset'),
    path('reset-password-confirm/<uidb64>/<token>/',     PasswordResetConfirmView.as_view(),   name='password_reset_confirm'),
    path('verify-email/',                                VerifyEmailAPIView.as_view(),         name='verify-email'),
    path('resend-otp/',                                  ResendOTPView.as_view(),              name='resend-otp'),

    # Router APRÈS
    path('', include(router.urls)),
]