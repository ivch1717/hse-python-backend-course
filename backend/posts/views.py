from django.db.models import Count, Avg  # <-- ДОБАВИЛИ
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Post, Comment
from .serializers import PostSerializer, CommentSerializer
from .permissions import IsAuthorOrReadOnly


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all().select_related("author").prefetch_related("likes", "comments")
    serializer_class = PostSerializer
    permission_classes = [IsAuthorOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def like(self, request, pk=None):
        post = self.get_object()
        post.likes.add(request.user)
        return Response({"status": "liked"}, status=status.HTTP_200_OK)

    @action(detail=True, methods=["delete"], permission_classes=[permissions.IsAuthenticated])
    def unlike(self, request, pk=None):
        post = self.get_object()
        post.likes.remove(request.user)
        return Response({"status": "unliked"}, status=status.HTTP_200_OK)

    @action(detail=False, methods=["get"])
    def light(self, request):
        qs = (
            Post.objects.select_related("author")
            .annotate(likes_count=Count("likes"), comments_count=Count("comments"))
            .order_by("-created_at")
            .values("id", "title", "author__username", "created_at", "likes_count", "comments_count")
        )

        data = [
            {
                "id": row["id"],
                "title": row["title"],
                "author": row["author__username"],
                "created_at": row["created_at"],
                "likes_count": row["likes_count"],
                "comments_count": row["comments_count"],
            }
            for row in qs
        ]
        return Response(data, status=status.HTTP_200_OK)

    @action(detail=False, methods=["get"])
    def stats(self, request):
        total_posts = Post.objects.count()
        total_comments = Comment.objects.count()

        avg_comments = (
            Post.objects.annotate(comments_cnt=Count("comments"))
            .aggregate(avg=Avg("comments_cnt"))["avg"]
            or 0
        )

        top_posts = (
            Post.objects.annotate(likes_cnt=Count("likes"))
            .order_by("-likes_cnt", "-created_at")[:5]
            .values("id", "title", "likes_cnt")
        )

        return Response(
            {
                "total_posts": total_posts,
                "total_comments": total_comments,
                "avg_comments_per_post": float(avg_comments),
                "top_posts_by_likes": list(top_posts),
            },
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["get"])
    def summary(self, request, pk=None):
        post = self.get_object()

        latest_comments = (
            Comment.objects.filter(post=post)
            .select_related("author")
            .order_by("-created_at")[:5]
            .values("id", "author__username", "body", "created_at")
        )

        return Response(
            {
                "id": post.id,
                "title": post.title,
                "likes_count": post.likes.count(),
                "comments_count": post.comments.count(),
                "latest_comments": list(latest_comments),
            },
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["get"])
    def comments_light(self, request, pk=None):
        post = self.get_object()
        qs = (
            Comment.objects.filter(post=post)
            .select_related("author")
            .order_by("created_at")
            .values("id", "author__username", "body", "created_at")
        )
        return Response(list(qs), status=status.HTTP_200_OK)


class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all().select_related("author", "post").prefetch_related("likes")
    serializer_class = CommentSerializer
    permission_classes = [IsAuthorOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def like(self, request, pk=None):
        comment = self.get_object()
        comment.likes.add(request.user)
        return Response({"status": "liked"}, status=status.HTTP_200_OK)

    @action(detail=True, methods=["delete"], permission_classes=[permissions.IsAuthenticated])
    def unlike(self, request, pk=None):
        comment = self.get_object()
        comment.likes.remove(request.user)
        return Response({"status": "unliked"}, status=status.HTTP_200_OK)

    @action(detail=False, methods=["get"])
    def top(self, request):
        qs = (
            Comment.objects.select_related("author", "post")
            .annotate(likes_count=Count("likes"))
            .order_by("-likes_count", "-created_at")[:10]
            .values("id", "post_id", "author__username", "likes_count", "created_at")
        )
        return Response(list(qs), status=status.HTTP_200_OK)