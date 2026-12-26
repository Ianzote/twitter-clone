from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import LoginView, ProfileViewSet, RegisterView, TweetViewSet, index

router = DefaultRouter()
router.register("tweets", TweetViewSet, basename="tweet")
router.register("profile", ProfileViewSet, basename="profile")

urlpatterns = [
    path("", index),
    path("api/register/", RegisterView.as_view()),
    path("api/login/", LoginView.as_view()),
    path("api/", include(router.urls)),
]
