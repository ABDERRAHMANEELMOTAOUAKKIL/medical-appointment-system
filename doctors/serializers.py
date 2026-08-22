from rest_framework import serializers
from doctors.models import Doctor, DoctorAvailability
from specialties.models import Specialty

from django.contrib.auth import get_user_model


User = get_user_model()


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



class DoctorCreateSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(
        write_only=True,
        min_length=8
    )
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    phone = serializers.CharField(
        required=False,
        allow_blank=True
    )

    specialty = serializers.PrimaryKeyRelatedField(
        queryset=Specialty.objects.all(),
        required=False,
        allow_null=True
    )
    experience = serializers.IntegerField(
        required=False,
        allow_null=True
    )
    bio = serializers.CharField(
        required=False,
        allow_blank=True
    )
    consultation_fee = serializers.DecimalField(
        max_digits=8,
        decimal_places=2,
        required=False,
        allow_null=True
    )

    def create(self, validated_data):
        specialty = validated_data.pop('specialty', None)
        experience = validated_data.pop('experience', None)
        bio = validated_data.pop('bio', '')
        consultation_fee = validated_data.pop(
            'consultation_fee',
            None
        )

        email = validated_data.pop('email')
        password = validated_data.pop('password')

        phone = validated_data.pop('phone', '')

        user = User.objects.create_user(
            email=email,
            password=password,
            first_name=validated_data['first_name'],
            last_name=validated_data['last_name'],
            phone=phone,
        )

        user.role = User.Roles.DOCTOR
        user.save(update_fields=['role'])

        doctor = Doctor.objects.create(
            user=user,
            specialty=specialty,
            experience=experience,
            bio=bio,
            consultation_fee=consultation_fee,
        )

        return doctor