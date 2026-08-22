from datetime import datetime, timedelta

from django.shortcuts import render
from rest_framework import viewsets
from appointments.models import Appointment
from doctors.models import Doctor, DoctorAvailability
from doctors.serializers import DoctorAvailabilitySerializer, DoctorCreateSerializer, DoctorSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError

from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from appointments.permissions import IsAdmin

# Create your views here.


class DoctorViewSet(viewsets.ModelViewSet):
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Doctor.objects.all()

    def perform_create(self, serializer):
        if self.request.user.role != 'DOCTOR':
            raise ValidationError("You must be a doctor to create a doctor profile.")
        
        if Doctor.objects.filter(user=self.request.user).exists():
            raise ValidationError("You already have a doctor profile.")


        serializer.save(user=self.request.user)


    def perform_update(self, serializer):
        doctor = self.get_object()

        if doctor.user != self.request.user:
            raise ValidationError("You can only update your own doctor profile.")

        serializer.save()


    def perform_destroy(self, instance):
        if instance.user != self.request.user:
            raise ValidationError("You can only delete your own doctor profile.")

        instance.delete()


class DoctorAvailabilityViewSet(viewsets.ModelViewSet):
    serializer_class = DoctorAvailabilitySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if user.role == 'DOCTOR':
            return DoctorAvailability.objects.filter(doctor__user=user)
 
        return DoctorAvailability.objects.all()

    def perform_create(self, serializer):

        if self.request.user.role != 'DOCTOR':
            raise ValidationError("You must be a doctor to create availability.")

        try:
            doctor = self.request.user.doctor_profile
        except AttributeError:
            raise ValidationError("You must have a doctor profile first.")

        serializer.save(doctor=doctor)

    def perform_update(self, serializer):

        availability = self.get_object()

        if availability.doctor.user != self.request.user:
            raise ValidationError("You can only update your own availability.")
        serializer.save()

    def perform_destroy(self, instance):
        if instance.doctor.user != self.request.user:
            raise ValidationError("You can only delete your own availability.")
        instance.delete()

    @action(detail=False, methods=['get'], url_path='available-slots')
    def available_slots(self, request):

        doctor_id = request.query_params.get('doctor')
        date = request.query_params.get('date')

        if not doctor_id or not date:
            raise ValidationError(
                "doctor and date are required."
            )

        try:
            doctor = Doctor.objects.get(id=doctor_id)
        except Doctor.DoesNotExist:
            raise ValidationError(
                "Doctor not found."
            )

        try:
            selected_date = datetime.strptime(
                date,
                '%Y-%m-%d'
            ).date()
        except ValueError:
            raise ValidationError(
                "Date must use YYYY-MM-DD format."
            )

        day_of_week = selected_date.weekday()

        availability = DoctorAvailability.objects.filter(
            doctor=doctor,
            day_of_week=day_of_week
        )

        if not availability.exists():
            return Response({
                'doctor': doctor.id,
                'date': date,
                'available_slots': []
            })

        booked_times = Appointment.objects.filter(
            doctor=doctor,
            appointment_date=selected_date
        ).exclude(
            status='CANCELLED'
        ).values_list(
            'appointment_time',
            flat=True
        )

        booked_times = set(booked_times)

        slots = []

        for period in availability:

            current_time = datetime.combine(
                selected_date,
                period.start_time
            )

            end_time = datetime.combine(
                selected_date,
                period.end_time
            )

            while current_time < end_time:

                current_time_only = current_time.time()

                if current_time_only not in booked_times:
                    slots.append(
                        current_time_only.strftime('%H:%M')
                    )

                current_time += timedelta(minutes=30)

        return Response({
            'doctor': doctor.id,
            'date': date,
            'available_slots': slots
        })


class DoctorCreateView(APIView):

    permission_classes = [IsAdmin]

    def post(self, request):

        serializer = DoctorCreateSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        doctor = serializer.save()

        return Response(
            DoctorSerializer(doctor).data,
            status=201
        )