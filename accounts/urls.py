

from django.urls import path

from accounts.views import MeView, RegisterViewSet


urlpatterns = [
    path('register/', RegisterViewSet.as_view(), name='register'),
    path('me/', MeView.as_view(), name='me'),
]