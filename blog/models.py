from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='Nom')
    slug = models.SlugField(max_length=100, unique=True)
    icon = models.CharField(max_length=10, blank=True, default='📁')

    class Meta:
        verbose_name = 'Kategoriya'
        verbose_name_plural = 'Kategoriyalar'

    def __str__(self):
        return self.name


class Position(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='Lavozim')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = 'Lavozim'
        verbose_name_plural = 'Lavozimlar'
        ordering = ['order', 'name']

    def __str__(self):
        return self.name


class Employee(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='employee_profile'
    )
    full_name = models.CharField(max_length=200, verbose_name="To'liq ism")
    position = models.ForeignKey(
        Position, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Lavozim'
    )
    phone = models.CharField(max_length=20, blank=True, default='')
    telegram_id = models.CharField(max_length=100, blank=True, default='')
    bio = models.TextField(blank=True, default='')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateField(auto_now_add=True)

    class Meta:
        verbose_name = 'Xodim'
        verbose_name_plural = 'Xodimlar'
        ordering = ['full_name']

    def __str__(self):
        return self.full_name

    def get_position_name(self):
        if self.position:
            return self.position.name
        return ''


class Post(models.Model):
    title = models.CharField(max_length=200, verbose_name='Sarlavha')
    content = models.TextField(verbose_name='Mazmun')
    image = models.ImageField(upload_to='posts/', blank=True, null=True, verbose_name='Rasm')
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Kategoriya'
    )
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Muallif')
    is_published = models.BooleanField(default=True, verbose_name='Nashr qilingan')
    views = models.PositiveIntegerField(default=0)
    date_posted = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = 'Post'
        verbose_name_plural = 'Postlar'
        ordering = ['-date_posted']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('post-detail', args=[self.pk])

    def get_author_position(self):
        try:
            return self.author.employee_profile.get_position_name()
        except Exception:
            return ''

    def get_author_avatar(self):
        try:
            if self.author.employee_profile.avatar:
                return self.author.employee_profile.avatar.url
        except Exception:
            pass
        return ''


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    name = models.CharField(max_length=100, verbose_name='Ism')
    body = models.TextField(verbose_name='Izoh')
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = 'Izoh'
        verbose_name_plural = 'Izohlar'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} — {self.post.title[:30]}'
