from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase

from posts.models import Post, Comment


class CustomActionsAPITestCase(APITestCase):
    def setUp(self):
        Post.objects.all().delete()
        Comment.objects.all().delete()
        User.objects.all().delete()
        self.author = User.objects.create_user(username="author", password="1234")
        self.user2 = User.objects.create_user(username="user2", password="1234")
        self.user3 = User.objects.create_user(username="user3", password="1234")

        self.post = Post.objects.create(
            author=self.author,
            title="Post title",
            body="Post body",
        )

        self.comment = Comment.objects.create(
            author=self.author,
            post=self.post,
            body="Comment body",
        )

    def test_like_post_authenticated(self):
        self.client.login(username="user2", password="1234")

        response = self.client.post(f"/api/posts/{self.post.id}/like/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.post.refresh_from_db()
        self.assertEqual(self.post.likes.count(), 1)

    def test_like_post_unauthorized(self):
        response = self.client.post(f"/api/posts/{self.post.id}/like/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_unlike_post_authenticated(self):
        self.post.likes.add(self.user2)
        self.client.login(username="user2", password="1234")

        response = self.client.delete(f"/api/posts/{self.post.id}/unlike/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.post.refresh_from_db()
        self.assertEqual(self.post.likes.count(), 0)

    def test_like_comment_authenticated(self):
        self.client.login(username="user2", password="1234")

        response = self.client.post(f"/api/comments/{self.comment.id}/like/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.comment.refresh_from_db()
        self.assertEqual(self.comment.likes.count(), 1)

    def test_unlike_comment_authenticated(self):
        self.comment.likes.add(self.user2)
        self.client.login(username="user2", password="1234")

        response = self.client.delete(f"/api/comments/{self.comment.id}/unlike/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.comment.refresh_from_db()
        self.assertEqual(self.comment.likes.count(), 0)

    def test_posts_light(self):
        self.post.likes.add(self.user2, self.user3)
        Comment.objects.create(author=self.user2, post=self.post, body="Another comment")

        response = self.client.get("/api/posts/light/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]["title"], "Post title")
        self.assertIn("likes_count", response.data[0])
        self.assertIn("comments_count", response.data[0])

    def test_posts_stats(self):
        self.post.likes.add(self.user2, self.user3)
        Comment.objects.create(author=self.user2, post=self.post, body="Another comment")

        response = self.client.get("/api/posts/stats/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("total_posts", response.data)
        self.assertIn("total_comments", response.data)
        self.assertIn("avg_comments_per_post", response.data)
        self.assertIn("top_posts_by_likes", response.data)

    def test_post_summary(self):
        Comment.objects.create(author=self.user2, post=self.post, body="Another comment")
        self.post.likes.add(self.user2)

        response = self.client.get(f"/api/posts/{self.post.id}/summary/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], self.post.id)
        self.assertIn("likes_count", response.data)
        self.assertIn("comments_count", response.data)
        self.assertIn("latest_comments", response.data)

    def test_post_comments_light(self):
        Comment.objects.create(author=self.user2, post=self.post, body="Another comment")

        response = self.client.get(f"/api/posts/{self.post.id}/comments_light/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 2)

    def test_comments_top(self):
        self.comment.likes.add(self.user2, self.user3)

        response = self.client.get("/api/comments/top/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)