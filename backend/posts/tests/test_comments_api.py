from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase

from posts.models import Post, Comment


class CommentAPITestCase(APITestCase):
    def setUp(self):
        Post.objects.all().delete()
        Comment.objects.all().delete()
        User.objects.all().delete()
        self.user = User.objects.create_user(username="author", password="1234")
        self.other_user = User.objects.create_user(username="other", password="1234")

        self.post = Post.objects.create(
            author=self.user,
            title="Post title",
            body="Post body",
        )

        self.comment = Comment.objects.create(
            author=self.user,
            post=self.post,
            body="Comment body",
        )

    def test_get_comments_list(self):
        response = self.client.get("/api/comments/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_get_comment_detail(self):
        response = self.client.get(f"/api/comments/{self.comment.id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["body"], "Comment body")

    def test_create_comment_authenticated(self):
        self.client.login(username="author", password="1234")

        data = {
            "post": self.post.id,
            "body": "New comment",
        }

        response = self.client.post("/api/comments/", data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Comment.objects.count(), 2)

    def test_create_comment_unauthorized(self):
        data = {
            "post": self.post.id,
            "body": "New comment",
        }

        response = self.client.post("/api/comments/", data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_update_comment_by_author(self):
        self.client.login(username="author", password="1234")

        data = {
            "body": "Updated comment",
        }

        response = self.client.patch(f"/api/comments/{self.comment.id}/", data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.comment.refresh_from_db()
        self.assertEqual(self.comment.body, "Updated comment")

    def test_update_comment_by_non_author(self):
        self.client.login(username="other", password="1234")

        data = {
            "body": "Hack comment",
        }

        response = self.client.patch(f"/api/comments/{self.comment.id}/", data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_comment_by_author(self):
        self.client.login(username="author", password="1234")

        response = self.client.delete(f"/api/comments/{self.comment.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Comment.objects.count(), 0)

    def test_delete_comment_by_non_author(self):
        self.client.login(username="other", password="1234")

        response = self.client.delete(f"/api/comments/{self.comment.id}/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Comment.objects.count(), 1)