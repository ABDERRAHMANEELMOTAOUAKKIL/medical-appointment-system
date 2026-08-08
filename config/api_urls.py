from rest_framework.routers import DefaultRouter

from doctors.views import DoctorViewSet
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
urlpatterns = router.urls