from rest_framework import serializers
from appointments.models import Appointment
from doctors.models import DoctorAvailability

class AppointmentSerializer(serializers.ModelSerializer):

    doctor_name = serializers.CharField(source='doctor.user.get_full_name', read_only=True)
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    class Meta:
        model = Appointment
        fields = ['id', 'patient', 'doctor', 'appointment_date', 'status', 'created_at', 'updated_at', 'doctor_name', 'patient_name', 'appointment_time', 'reason', 'doctor_notes']
        read_only_fields = ['id', 'patient', 'doctor_name', 'patient_name', 'created_at', 'updated_at']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            if request.user.role == 'PATIENT':
                self.fields['status'].read_only = True
                self.fields['doctor_notes'].read_only = True

            if self.instance:
                self.fields['doctor'].read_only = True

            elif request.user.role == 'DOCTOR':
                self.fields['patient'].read_only = True
                self.fields['reason'].read_only = True

    # preventing double-booking.
    def validate(self, attrs):
        doctor = attrs.get('doctor', self.instance.doctor if self.instance else None)
        appointment_date = attrs.get('appointment_date', self.instance.appointment_date if self.instance else None)
        appointment_time = attrs.get('appointment_time', self.instance.appointment_time if self.instance else None)
         # Check doctor's working hours
        day_of_week = appointment_date.weekday()

        is_available = DoctorAvailability.objects.filter(
            doctor=doctor,
            day_of_week=day_of_week,
            start_time__lte=appointment_time,
            end_time__gte=appointment_time
        ).exists()

        if not is_available:
            raise serializers.ValidationError("This doctor is not available for the selected date and time.")

        # Check double booking
        existing_appointments = Appointment.objects.filter(
            doctor=doctor,
            appointment_date=appointment_date,
            appointment_time=appointment_time
        ).exclude(status='CANCELLED')

        if self.instance:
            existing_appointments = existing_appointments.exclude(id=self.instance.id)

        if existing_appointments.exists():
            raise serializers.ValidationError("This doctor is already booked for the selected date and time.")

        return attrs

