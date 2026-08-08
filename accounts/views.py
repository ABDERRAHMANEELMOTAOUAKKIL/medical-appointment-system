from django.shortcuts import render
from rest_framework import generics, viewsets
from rest_framework.permissions import AllowAny
from accounts.models import User
from accounts.serializers import RegisterSerializer

# Create your views here.

class RegisterViewSet(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]