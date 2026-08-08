from django.shortcuts import render
from rest_framework import viewsets

from patients.models import Patient
from patients.serializers import PatientSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError
# Create your views here.


class PatientViewSet(viewsets.ModelViewSet):    
    queryset = Patient.objects.all()
    serializer_class = PatientSerializer 
    permission_classes = [IsAuthenticated]   

    def get_queryset(self):
        return Patient.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        if Patient.objects.filter(user=self.request.user).exists():
            raise ValidationError("You already have a patient profile.")
        
        serializer.save(user=self.request.user)
