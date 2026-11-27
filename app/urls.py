from django.urls import path
from .views import *
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('',          homepage,      name='home'),
    path('home',      homepage,      name='homepage'),
    path('register',  registerpage,  name='register'),
    path('login',     loginpage,     name='login'),
    path('logout',    logoutpage,    name='logout'),

    # Dashboard & Profile
    path('dash',      dashboard,     name='dash'),
    path('profile',   profilepage,   name='profile'),
    path('proedit',   profileedit,   name='proedit'),

    # Books
    path('managepage',               managepage,   name='managepage'),
    path('addbook',                  addbook,      name='addbook'),
    path('viewbook/<int:bid>',       viewbook,     name='viewbook'),
    path('deletebook/<int:bid>',     deletebook,   name='deletebook'),
    path('editbook/<int:bid>',       editbook,     name='editbook'),

    # Authors
    path('authors',                  authorslist,   name='authors'),
    path('author/<int:aid>',         author_detail, name='author_detail'),
    path('addauthor',                addauthor,     name='addauthor'),

    # Search
    path('search',                   searchbooks,  name='search'),

    # Borrow / Return
    path('borrow/<int:bid>',         borrowbook,   name='borrowbook'),
    path('return/<int:borrow_id>',   returnbook,   name='returnbook'),
    path('myborrows',                myborrows,    name='myborrows'),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)