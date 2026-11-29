from django.shortcuts import render, redirect, get_object_or_404
from .forms import *
from .models import *
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Q, Count



#------------------------------------------------------------ Auth Views -------------------------------------------------------------------------------
def registerpage(request):
    if request.method == 'POST':
        form = Registerform(request.POST)
        if form.is_valid():
            usr = form.save()
            Profile.objects.create(user=usr)
            messages.success(request, "Account created successfully! Please log in.")
            return redirect(loginpage)
    else:
        form = Registerform()
    return render(request, 'registerpage.html', {'form': form})


def loginpage(request):
    if request.user.is_authenticated:
        return redirect(homepage)
    if request.method == 'POST':
        n1 = request.POST.get('n1')
        p1 = request.POST.get('p1')
        user = authenticate(request, username=n1, password=p1)
        if user:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect(homepage)
        else:
            messages.error(request, "Invalid username or password. Please try again.")
    return render(request, 'loginpage.html')


def homepage(request):
    books = Books.objects.all().order_by('-id')
    genre_q = request.GET.get('genre', '')
    search_q = request.GET.get('q', '')
    if genre_q:
        books = books.filter(genre=genre_q)
    if search_q:
        books = books.filter(
            Q(title__icontains=search_q) |
            Q(author__icontains=search_q) |
            Q(des__icontains=search_q)
        )
    genres = Books.GENRE_CHOICES
    total_books = Books.objects.count()
    total_authors = Author.objects.count()
    context = {
        'books': books,
        'genres': genres,
        'genre_q': genre_q,
        'search_q': search_q,
        'total_books': total_books,
        'total_authors': total_authors,
    }
    return render(request, 'homepage.html', context)


@login_required(login_url='login')
def logoutpage(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect(homepage)


# ─── Profile Views ────────────────────────────────────────────────────────────

@login_required(login_url='login')
def profilepage(request):
    pro = get_object_or_404(Profile, user=request.user)
    borrows = Borrow.objects.filter(user=request.user).select_related('book')
    return render(request, 'profile.html', {'pro': pro, 'borrows': borrows})


@login_required(login_url='login')
def profileedit(request):
    pro = get_object_or_404(Profile, user=request.user)
    if request.method == 'POST':
        form = Profileform(request.POST, request.FILES, instance=pro)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect(profilepage)
    else:
        form = Profileform(instance=pro)
    return render(request, 'profileedit.html', {'form': form})


# ─── Dashboard ────────────────────────────────────────────────────────────────

@login_required(login_url='login')
def dashboard(request):
    total_books = Books.objects.count()
    total_authors = Author.objects.count()
    recent_books = Books.objects.order_by('-id')[:6]
    genre_counts = (
        Books.objects.values('genre')
        .annotate(count=Count('id'))
        .order_by('-count')
    )
    if request.user.is_authenticated:
        my_borrows = Borrow.objects.filter(user=request.user, status='active').select_related('book')
    else:
        my_borrows = []
    context = {
        'total_books': total_books,
        'total_authors': total_authors,
        'recent_books': recent_books,
        'genre_counts': genre_counts,
        'my_borrows': my_borrows,
    }
    return render(request, 'dashboard.html', context)


# ─── Author Views ─────────────────────────────────────────────────────────────

@login_required(login_url='login')
def authorslist(request):
    authors = Author.objects.all()
    return render(request, 'authors.html', {'authors': authors})


@login_required(login_url='login')
def author_detail(request, aid):
    author = get_object_or_404(Author, id=aid)
    books = Books.objects.filter(author__icontains=author.user)
    return render(request, 'author_detail.html', {'author': author, 'books': books})


@login_required(login_url='login')
def addauthor(request):
    if request.method == 'POST':
        form = Authorform(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Author added successfully!")
            return redirect(managepage)
    else:
        form = Authorform()
    return render(request, 'addauthor.html', {'form': form})


# ─── Book Views ───────────────────────────────────────────────────────────────

@login_required(login_url='login')
def addbook(request):
    if request.method == 'POST':
        form = Bookform(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Book added successfully!")
            return redirect(managepage)
    else:
        form = Bookform()
    return render(request, 'addbook.html', {'form': form})


@login_required(login_url='login')
def managepage(request):
    search_q = request.GET.get('q', '')
    books = Books.objects.all().order_by('-id')
    if search_q:
        books = books.filter(
            Q(title__icontains=search_q) |
            Q(author__icontains=search_q)
        )
    return render(request, 'manage.html', {'book': books, 'search_q': search_q, 'total': books.count()})


def viewbook(request, bid):
    book = get_object_or_404(Books, id=bid)
    already_borrowed = False
    if request.user.is_authenticated:
        already_borrowed = Borrow.objects.filter(
            user=request.user, book=book, status='active'
        ).exists()
    return render(request, 'viewbook.html', {'book': book, 'already_borrowed': already_borrowed})


@login_required(login_url='login')
def editbook(request, bid):
    book = get_object_or_404(Books, id=bid)
    if request.method == 'POST':
        form = Bookform(request.POST, request.FILES, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, "Book updated successfully!")
            return redirect(managepage)
    else:
        form = Bookform(instance=book)
    return render(request, 'editbook.html', {'form': form, 'book': book})


@login_required(login_url='login')
def deletebook(request, bid):
    book = get_object_or_404(Books, id=bid)
    if request.method == 'POST':
        book.delete()
        messages.success(request, f'"{book.title}" has been deleted.')
        return redirect(managepage)
    return render(request, 'deletebook.html', {'book': book})


# ─── Search View ──────────────────────────────────────────────────────────────

def searchbooks(request):
    q = request.GET.get('q', '').strip()
    genre_q = request.GET.get('genre', '')
    books = Books.objects.all()
    if q:
        books = books.filter(
            Q(title__icontains=q) |
            Q(author__icontains=q) |
            Q(des__icontains=q)
        )
    if genre_q:
        books = books.filter(genre=genre_q)
    genres = Books.GENRE_CHOICES
    return render(request, 'searchresults.html', {
        'books': books,
        'q': q,
        'genre_q': genre_q,
        'genres': genres,
    })


# ─── Borrow / Return Views ────────────────────────────────────────────────────

@login_required(login_url='login')
def borrowbook(request, bid):
    book = get_object_or_404(Books, id=bid)
    if book.available_copies < 1:
        messages.error(request, "No copies of this book are currently available.")
        return redirect('viewbook', bid=bid)
    already = Borrow.objects.filter(user=request.user, book=book, status='active').exists()
    if already:
        messages.warning(request, "You have already borrowed this book.")
        return redirect('viewbook', bid=bid)
    if request.method == 'POST':
        form = BorrowForm(request.POST)
        if form.is_valid():
            borrow = form.save(commit=False)
            borrow.user = request.user
            borrow.book = book
            borrow.save()
            book.available_copies = max(0, book.available_copies - 1)
            book.save()
            messages.success(request, f'You have borrowed "{book.title}". Due on {borrow.due_date}.')
            return redirect('myborrows')
    else:
        form = BorrowForm()
    return render(request, 'borrowbook.html', {'form': form, 'book': book})


@login_required(login_url='login')
def returnbook(request, borrow_id):
    borrow = get_object_or_404(Borrow, id=borrow_id, user=request.user)
    if request.method == 'POST':
        borrow.status = 'returned'
        borrow.return_date = timezone.now().date()
        borrow.save()
        borrow.book.available_copies += 1
        borrow.book.save()
        messages.success(request, f'"{borrow.book.title}" returned successfully. Thank you!')
        return redirect('myborrows')
    return render(request, 'returnbook.html', {'borrow': borrow})


@login_required(login_url='login')
def myborrows(request):
    active = Borrow.objects.filter(user=request.user, status='active').select_related('book')
    returned = Borrow.objects.filter(user=request.user, status='returned').select_related('book')
    today = timezone.now().date()
    return render(request, 'myborrows.html', {
        'active_borrows': active,
        'returned_borrows': returned,
        'today': today,
    })