from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404, render
from rest_framework import permissions, status, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Profile, Tweet
from .serializers import CommentSerializer, ProfileSerializer, RegisterSerializer, TweetSerializer

User = get_user_model()


def index(request):
    return render(request, "index.html")


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        Profile.objects.create(user=user)
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"username": user.username, "token": token.key}, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        user = get_object_or_404(User, username=request.data.get("username"))
        if not user.check_password(request.data.get("password", "")):
            return Response({"detail": "Senha inválida."}, status=status.HTTP_400_BAD_REQUEST)
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"username": user.username, "token": token.key})


class TweetViewSet(viewsets.ModelViewSet):
    serializer_class = TweetSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    queryset = Tweet.objects.all()

    def get_queryset(self):
        if self.action == "feed":
            profile, _ = Profile.objects.get_or_create(user=self.request.user)
            return Tweet.objects.filter(author__in=list(profile.following.all()) + [self.request.user])
        return Tweet.objects.all()

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(detail=False, methods=["get"], permission_classes=[permissions.IsAuthenticated])
    def feed(self, request):
        return Response(self.get_serializer(self.get_queryset(), many=True).data)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def like(self, request, pk=None):
        tweet = self.get_object()
        if request.user in tweet.likes.all():
            tweet.likes.remove(request.user)
        else:
            tweet.likes.add(request.user)
        return Response({"likes_count": tweet.likes.count()})

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def comment(self, request, pk=None):
        serializer = CommentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(author=request.user, tweet=self.get_object())
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ProfileViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def list(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        return Response(ProfileSerializer(profile).data)

    @action(detail=False, methods=["patch"])
    def update_profile(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        serializer = ProfileSerializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        if request.data.get("password"):
            request.user.set_password(request.data["password"])
            request.user.save()
        return Response(serializer.data)

    @action(detail=False, methods=["post"], url_path="follow/(?P<username>[^/.]+)")
    def follow(self, request, username=None):
        target = get_object_or_404(User, username=username)
        profile, _ = Profile.objects.get_or_create(user=request.user)
        if target in profile.following.all():
            profile.following.remove(target)
        else:
            profile.following.add(target)
        return Response(ProfileSerializer(profile).data)
