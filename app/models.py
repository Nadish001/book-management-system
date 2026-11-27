from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


# Create your models here.
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(blank=True)
    email = models.EmailField(blank=True)
    phone = models.IntegerField(null=True, blank=True)
    pro_pic = models.ImageField(upload_to='profile', blank=True)

    def __str__(self):
        return self.user.username


class Author(models.Model):
    user = models.CharField(max_length=100)
    age = models.IntegerField(null=True, blank=True)
    email = models.EmailField(blank=True)
    bio = models.TextField(blank=True)

    def __str__(self):
        return self.user


class Books(models.Model):
    GENRE_CHOICES = [
        ('fantasy', 'Fantasy'),
        ('scifi', 'Science Fiction'),
        ('mystery', 'Mystery / Thriller'),
        ('romance', 'Romance'),
        ('history', 'History'),
        ('biography', 'Biography / Memoir'),
        ('selfhelp', 'Self-help'),
        ('business', 'Business / Finance'),
        ('tech', 'Technology / Programming'),
        ('other', 'Other'),
    ]
    title = models.CharField(max_length=200)
    des = models.TextField()
    genre = models.CharField(max_length=20, choices=GENRE_CHOICES, default='other')
    author = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    cover_pic = models.ImageField(upload_to='coverpage', blank=True)
    added_on = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    available_copies = models.IntegerField(default=1)

    def __str__(self):
        return self.title

    class Meta:
        verbose_name_plural = "Books"


class Borrow(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('returned', 'Returned'),
        ('overdue', 'Overdue'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='borrows')
    book = models.ForeignKey(Books, on_delete=models.CASCADE, related_name='borrows')
    borrow_date = models.DateTimeField(auto_now_add=True)
    due_date = models.DateField()
    return_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')

    def __str__(self):
        return f"{self.user.username} — {self.book.title}"

    def is_overdue(self):
        if self.status == 'active' and self.due_date < timezone.now().date():
            return True
        return False

    class Meta:
        ordering = ['-borrow_date']
