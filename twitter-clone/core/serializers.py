from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Comment, Profile, Tweet

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "email", "password"]

    def create(self, validated):
        return User.objects.create_user(**validated)


class ProfileSerializer(serializers.ModelSerializer):
    username = serializers.ReadOnlyField(source="user.username")
    following = serializers.SlugRelatedField(many=True, read_only=True, slug_field="username")
    followers = serializers.SerializerMethodField()

    class Meta:
        model = Profile
        fields = ["username", "name", "photo", "following", "followers"]

    def get_followers(self, obj):
        return list(obj.user.followers.values_list("user__username", flat=True))


class CommentSerializer(serializers.ModelSerializer):
    author = serializers.ReadOnlyField(source="author.username")

    class Meta:
        model = Comment
        fields = ["id", "author", "text", "created_at"]


class TweetSerializer(serializers.ModelSerializer):
    author = serializers.ReadOnlyField(source="author.username")
    likes_count = serializers.SerializerMethodField()
    comments = CommentSerializer(many=True, read_only=True)

    class Meta:
        model = Tweet
        fields = ["id", "author", "text", "created_at", "likes_count", "comments"]

    def get_likes_count(self, obj):
        return obj.likes.count()
