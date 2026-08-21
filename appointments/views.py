from rest_framework.decorators import action
from django.shortcuts import render
from rest_framework import viewsets
from rest_framework.response import Response
from appointments.models import Appointment
from appointments.serializers import AppointmentSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError
from appointments.permissions import IsPatient, IsDoctor, IsAdmin, IsAppointmentParticipant
# Create your views here.

class AppointmentViewSet(viewsets.ModelViewSet):
    queryset = Appointment.objects.all()
    serializer_class = AppointmentSerializer    
    permission_classes = [IsAppointmentParticipant]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'DOCTOR':
            return Appointment.objects.filter(doctor__user=user)
        elif user.role == 'PATIENT':
            return Appointment.objects.filter(patient__user=user)
        else:
            return Appointment.objects.none()

    def perform_create(self, serializer):
        if self.request.user.role != 'PATIENT':
            raise ValidationError("You must be a patient to create an appointment.")
        try:
            patient = self.request.user.patient_profile
        except AttributeError:
            raise ValidationError("You must have a patient profile to create an appointment.") 

        serializer.save(patient=patient)

    def perform_update(self, serializer):

        appointment = self.get_object()
        user = self.request.user

        old_status = appointment.status
        new_status = serializer.validated_data.get(
            'status',
            old_status
        )

        # -------------------------
        # PATIENT
        # -------------------------
        if user.role == 'PATIENT':

            if appointment.patient.user != user:
                raise ValidationError(
                    "You can only update your own appointments."
                )

            # Patient cannot change the status
            if new_status != old_status:
                raise ValidationError(
                    "Patients cannot change appointment status."
                )

            serializer.save()

        # -------------------------
        # DOCTOR
        # -------------------------
        elif user.role == 'DOCTOR':

            if appointment.doctor.user != user:
                raise ValidationError(
                    "You can only update appointments assigned to you."
                )

            # Check status transition
            valid_transitions = {
                'PENDING': ['CONFIRMED', 'CANCELLED'],
                'CONFIRMED': ['COMPLETED', 'CANCELLED'],
                'CANCELLED': [],
                'COMPLETED': [],
            }

            if new_status != old_status:

                if new_status not in valid_transitions.get(
                    old_status,
                    []
                ):
                    raise ValidationError(
                        f"Invalid status transition: "
                        f"{old_status} → {new_status}"
                    )

            serializer.save()

        else:
            raise ValidationError(
                "You are not allowed to update appointments."
            )

    def destroy(self, request, *args, **kwargs):
        raise ValidationError("Appointments cannot be deleted. Cancel the appointment instead by updating its status to 'CANCELLED'.")


    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        appointment = self.get_object()
        user = request.user

        # Only the patient can cancel their appointment
        if user.role != 'PATIENT':
            raise ValidationError(
                "Only patients can cancel appointments."
            )

        # Make sure the appointment belongs to this patient
        if appointment.patient.user != user:
            raise ValidationError(
                "You can only cancel your own appointments."
            )

        # Cannot cancel a completed appointment
        if appointment.status == 'COMPLETED':
            raise ValidationError(
                "A completed appointment cannot be cancelled."
            )

        # Already cancelled
        if appointment.status == 'CANCELLED':
            raise ValidationError(
                "This appointment is already cancelled."
            )

        appointment.status = 'CANCELLED'
        appointment.save()

        return Response(
            {
                "message": "Appointment cancelled successfully.",
                "appointment": AppointmentSerializer(appointment).data
            }
        )