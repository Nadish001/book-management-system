from django.contrib import admin
from .models import Profile, Author, Books, Borrow

@admin.register(Books)
class BooksAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'genre', 'price', 'available_copies']
    list_filter = ['genre']
    search_fields = ['title', 'author']

@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ['user', 'email', 'age']
    search_fields = ['user']

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'email', 'phone']

@admin.register(Borrow)
class BorrowAdmin(admin.ModelAdmin):
    list_display = ['user', 'book', 'borrow_date', 'due_date', 'status']
    list_filter = ['status']
    search_fields = ['user__username', 'book__title']
