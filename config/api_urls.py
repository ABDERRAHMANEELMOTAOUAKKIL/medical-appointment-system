from rest_framework.routers import DefaultRouter

from appointments.views import AppointmentViewSet
from doctors.views import DoctorAvailabilityViewSet, DoctorViewSet
from patients.views import PatientViewSet
from specialties.views import SpecialtyViewSet


router = DefaultRouter()

router.register(
    r'doctors',
    DoctorViewSet,
    basename='doctor'
)

router.register(
    r'specialties',
    SpecialtyViewSet,
    basename='specialty'
)

router.register(
    r'patients',
    PatientViewSet,
    basename='patient'
)
router.register(
    r'appointments',
    AppointmentViewSet,
    basename='appointment'
)

router.register(
    r'availability',
    DoctorAvailabilityViewSet,
    basename='availability'
)

urlpatterns = router.urls