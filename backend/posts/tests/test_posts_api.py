from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase

from posts.models import Post


class PostAPITestCase(APITestCase):
    def setUp(self):
        Post.objects.all().delete()
        User.objects.all().delete()
        self.user = User.objects.create_user(username="author", password="1234")
        self.other_user = User.objects.create_user(username="other", password="1234")

        self.post = Post.objects.create(
            author=self.user,
            title="Test post",
            body="Test body",
        )

    def test_get_posts_list(self):
        response = self.client.get("/api/posts/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_get_post_detail(self):
        response = self.client.get(f"/api/posts/{self.post.id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Test post")

    def test_create_post_authenticated(self):
        self.client.login(username="author", password="1234")

        data = {
            "title": "New post",
            "body": "New body",
        }

        response = self.client.post("/api/posts/", data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Post.objects.count(), 2)

    def test_create_post_unauthorized(self):
        data = {
            "title": "New post",
            "body": "New body",
        }

        response = self.client.post("/api/posts/", data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_update_post_by_author(self):
        self.client.login(username="author", password="1234")

        data = {
            "title": "Updated title",
            "body": "Updated body",
        }

        response = self.client.patch(f"/api/posts/{self.post.id}/", data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "Updated title")

    def test_update_post_by_non_author(self):
        self.client.login(username="other", password="1234")

        data = {
            "title": "Hack title",
        }

        response = self.client.patch(f"/api/posts/{self.post.id}/", data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_post_by_author(self):
        self.client.login(username="author", password="1234")

        response = self.client.delete(f"/api/posts/{self.post.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Post.objects.count(), 0)

    def test_delete_post_by_non_author(self):
        self.client.login(username="other", password="1234")

        response = self.client.delete(f"/api/posts/{self.post.id}/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Post.objects.count(), 1)