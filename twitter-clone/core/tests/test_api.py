from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from core.models import Profile, Tweet

User = get_user_model()


class TwitterTests(APITestCase):
    def setUp(self):
        self.ana = User.objects.create_user(username="ana", password="senha12345")
        self.bia = User.objects.create_user(username="bia", password="senha12345")
        Profile.objects.create(user=self.ana)
        Profile.objects.create(user=self.bia)

    def test_cadastro_e_login(self):
        r = self.client.post("/api/register/", {"username": "caio", "password": "senha12345"}, format="json")
        self.assertEqual(r.status_code, 201)
        r = self.client.post("/api/login/", {"username": "caio", "password": "senha12345"}, format="json")
        self.assertIn("token", r.data)

    def test_feed_so_de_quem_segue(self):
        Tweet.objects.create(author=self.bia, text="oi")
        self.client.force_authenticate(self.ana)
        self.assertEqual(len(self.client.get("/api/tweets/feed/").data), 0)
        self.client.post("/api/profile/follow/bia/", {}, format="json")
        self.assertEqual(len(self.client.get("/api/tweets/feed/").data), 1)

    def test_curtir_e_comentar(self):
        tweet = Tweet.objects.create(author=self.bia, text="oi")
        self.client.force_authenticate(self.ana)
        self.assertEqual(self.client.post(f"/api/tweets/{tweet.pk}/like/", {}, format="json").data["likes_count"], 1)
        r = self.client.post(f"/api/tweets/{tweet.pk}/comment/", {"text": "legal"}, format="json")
        self.assertEqual(r.status_code, 201)
