from django.shortcuts import render
from rest_framework import viewsets
from specialties.models import Specialty
from specialties.serializers import SpecialtySerializer
from rest_framework.permissions import IsAuthenticated
# Create your views here.


class SpecialtyViewSet(viewsets.ModelViewSet):
    queryset = Specialty.objects.all()
    serializer_class = SpecialtySerializer
    permission_classes = [IsAuthenticated]
