from django.shortcuts import render
from rest_framework import viewsets
from doctors.models import Doctor
from doctors.serializers import DoctorSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError
# Create your views here.


class DoctorViewSet(viewsets.ModelViewSet):
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Doctor.objects.all()

    def perform_create(self, serializer):
        if Doctor.objects.filter(user=self.request.user).exists():
            raise ValidationError("You already have a doctor profile.")

        if self.request.user.role != 'DOCTOR':
            raise ValidationError("You must be a doctor to create a doctor profile.")

        serializer.save(user=self.request.user)