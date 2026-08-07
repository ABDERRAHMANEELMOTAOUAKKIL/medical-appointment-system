from rest_framework import serializers
from doctors.models import Doctor

class DoctorSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    specialty_name = serializers.CharField(source='specialty.name', read_only=True)
    class Meta:
        model = Doctor
        fields = ['id', 'user', 'specialty', 'bio', 'image', 'experience', 'consultation_fee', 'full_name', 'specialty_name']

    def get_full_name(self, obj):
        return obj.user.get_full_name()