from django.db import migrations

def seed(apps, schema_editor):
    User = apps.get_model("auth", "User")  # <-- ВАЖНО
    Post = apps.get_model("posts", "Post")
    Comment = apps.get_model("posts", "Comment")

    u1, _ = User.objects.get_or_create(username="alice", defaults={"email": "alice@example.com"})
    u2, _ = User.objects.get_or_create(username="bob", defaults={"email": "bob@example.com"})
    u3, _ = User.objects.get_or_create(username="charlie", defaults={"email": "charlie@example.com"})

    p1 = Post.objects.create(author=u1, title="Hello", body="My first post")
    p2 = Post.objects.create(author=u2, title="DRF", body="Working with viewsets")
    p3 = Post.objects.create(author=u1, title="Django", body="Migrations and models")

    c1 = Comment.objects.create(author=u2, post=p1, body="Nice!")
    c2 = Comment.objects.create(author=u1, post=p1, body="Thanks!")
    c3 = Comment.objects.create(author=u3, post=p2, body="Great info")

    p1.likes.add(u2, u3)
    p2.likes.add(u1)
    c1.likes.add(u1)
    c3.likes.add(u1, u2)

def unseed(apps, schema_editor):
    Post = apps.get_model("posts", "Post")
    Comment = apps.get_model("posts", "Comment")
    Comment.objects.all().delete()
    Post.objects.all().delete()

class Migration(migrations.Migration):
    dependencies = [
        ("posts", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed, reverse_code=unseed),
    ]