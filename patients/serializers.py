from rest_framework import serializers
from patients.models import Patient

class PatientSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    class Meta:
        model = Patient
        fields = ['id', 'user', 'date_of_birth', 'gender', 'address', 'full_name', 'emergency_contact', 'emergency_phone', 'blood_type', 'created_at', 'updated_at']
        read_only_fields = ['id', 'user', 'full_name', 'created_at', 'updated_at']

    def get_full_name(self, obj):
        return obj.user.get_full_name()
    