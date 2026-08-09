from rest_framework.permissions import BasePermission


class IsPatient(BasePermission):
    """
    Allow access only to authenticated patients.
    """

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'PATIENT'


class IsDoctor(BasePermission):
    """
    Allow access only to authenticated doctors.
    """

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'DOCTOR'

class IsAdmin(BasePermission):
    """
    Allow access only to authenticated admins.
    """

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'ADMIN'


class IsAppointmentParticipant(BasePermission):
    """
    Allows doctors and patients to access only
    appointments they are involved in.
    """

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ['DOCTOR', 'PATIENT']
    
    def has_object_permission(self, request, view, obj):

        if request.user.role == 'DOCTOR':
            return obj.doctor.user == request.user

        if request.user.role == 'PATIENT':
            return obj.patient.user == request.user
        return False