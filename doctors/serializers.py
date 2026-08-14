from rest_framework import serializers
from doctors.models import Doctor, DoctorAvailability

class DoctorSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    specialty_name = serializers.CharField(source='specialty.name', read_only=True)
    class Meta:
        model = Doctor
        fields = ['id', 'user', 'specialty', 'bio', 'image', 'experience', 'consultation_fee', 'full_name', 'specialty_name']

    def get_full_name(self, obj):
        return obj.user.get_full_name()


class DoctorAvailabilitySerializer(serializers.ModelSerializer):
    doctor_name = serializers.CharField(source='doctor.user.get_full_name', read_only=True)
    day_name = serializers.CharField(source='get_day_of_week_display', read_only=True)

    class Meta:
        model = DoctorAvailability
        fields = ['id', 'doctor', 'doctor_name', 'day_of_week', 'day_name', 'start_time', 'end_time']
        read_only_fields = ['id', 'doctor','doctor_name', 'day_name']

    def validate(self, attrs):
        start_time = attrs.get('start_time', self.instance.start_time if self.instance else None)
        end_time = attrs.get('end_time', self.instance.end_time if self.instance else None)

        if start_time and end_time and start_time >= end_time:
            raise serializers.ValidationError("End time must be later than start time.")

        return attrs