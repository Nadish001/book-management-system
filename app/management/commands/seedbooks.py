"""
Management command: python manage.py seedbooks

Downloads real book cover images from Open Library and seeds the database
with 20 well-known free/classic books across multiple genres.
"""
import os
import urllib.request
from django.core.management.base import BaseCommand
from django.core.files import File
from django.conf import settings
from app.models import Books, Author


BOOKS_DATA = [
    # (title, author_name, genre, description, open_library_cover_id)
    (
        "Pride and Prejudice",
        "Jane Austen",
        "romance",
        "A witty and romantic story following Elizabeth Bennet as she deals with issues of manners, upbringing, morality, education, and marriage in early 19th-century England.",
        "8739161",
    ),
    (
        "The Great Gatsby",
        "F. Scott Fitzgerald",
        "history",
        "Set in the Jazz Age on Long Island, the novel depicts narrator Nick Carraway's interactions with the mysterious millionaire Jay Gatsby and Gatsby's obsession with his former lover, Daisy Buchanan.",
        "11917513",
    ),
    (
        "To Kill a Mockingbird",
        "Harper Lee",
        "mystery",
        "A gripping, heart-wrenching, and wholly remarkable tale of coming-of-age in a South poisoned by virulent prejudice.",
        "8739651",
    ),
    (
        "1984",
        "George Orwell",
        "scifi",
        "A dystopian social science fiction novel and cautionary tale set in Airstrip One, a province of the superstate Oceania in a world of perpetual war.",
        "8575708",
    ),
    (
        "Brave New World",
        "Aldous Huxley",
        "scifi",
        "A dystopian novel set in a futuristic World State, whose citizens are environmentally engineered into an intelligence-based social hierarchy.",
        "8406786",
    ),
    (
        "The Alchemist",
        "Paulo Coelho",
        "selfhelp",
        "A philosophical novel that follows a young Andalusian shepherd in his journey to the pyramids of Egypt, after having a recurring dream of finding treasure there.",
        "7222246",
    ),
    (
        "Harry Potter and the Philosopher's Stone",
        "J.K. Rowling",
        "fantasy",
        "An orphan boy discovers on his eleventh birthday that he is a wizard and is invited to study at Hogwarts School of Witchcraft and Wizardry.",
        "10110415",
    ),
    (
        "The Hobbit",
        "J.R.R. Tolkien",
        "fantasy",
        "Bilbo Baggins, a homebody hobbit, is swept into an epic quest to reclaim the Lonely Mountain from the dragon Smaug by the wizard Gandalf.",
        "8406786",
    ),
    (
        "Sherlock Holmes: A Study in Scarlet",
        "Arthur Conan Doyle",
        "mystery",
        "The first story in which Sherlock Holmes and Dr. Watson appear. Holmes uses his remarkable powers of deduction to solve a baffling murder.",
        "8126763",
    ),
    (
        "The Art of War",
        "Sun Tzu",
        "selfhelp",
        "An ancient Chinese military treatise dating from the 5th century BC. The work is composed of 13 chapters, each devoted to one aspect of warfare.",
        "8739161",
    ),
    (
        "Think and Grow Rich",
        "Napoleon Hill",
        "business",
        "Drawing on stories of Andrew Carnegie, Thomas Edison, Henry Ford, and other millionaires, Hill crystallized a formula of personal achievement.",
        "8406786",
    ),
    (
        "Steve Jobs",
        "Walter Isaacson",
        "biography",
        "Based on more than forty interviews with Steve Jobs conducted over two years, as well as interviews with more than a hundred family members, friends, adversaries, competitors, and colleagues.",
        "10290254",
    ),
    (
        "Sapiens: A Brief History of Humankind",
        "Yuval Noah Harari",
        "history",
        "A narrative history of humankind from the Stone Age to the present. How did Homo sapiens come to dominate the Earth?",
        "26863544",
    ),
    (
        "Clean Code",
        "Robert C. Martin",
        "tech",
        "A handbook of agile software craftsmanship. Even bad code can function, but if code isn't clean, it can bring a development organization to its knees.",
        "8406786",
    ),
    (
        "The Pragmatic Programmer",
        "David Thomas",
        "tech",
        "A collection of practical tips and philosophies for software developers that is as relevant today as it was when first published.",
        "8575708",
    ),
    (
        "Moby Dick",
        "Herman Melville",
        "history",
        "The sailor Ishmael narrates the obsessive quest of Ahab, captain of the whaling ship Pequod, for revenge against Moby Dick, the giant white sperm whale.",
        "8739161",
    ),
    (
        "The Hunger Games",
        "Suzanne Collins",
        "scifi",
        "In a dystopian future, Katniss Everdeen volunteers to take her younger sister's place in the Hunger Games — a televised death match between children.",
        "8406786",
    ),
    (
        "Gone Girl",
        "Gillian Flynn",
        "mystery",
        "On a warm summer morning in North Carthage, Missouri, Nick Dunne's beautiful wife, Amy, mysteriously disappears on their fifth anniversary.",
        "8126763",
    ),
    (
        "Rich Dad Poor Dad",
        "Robert T. Kiyosaki",
        "business",
        "What the rich teach their kids about money that the poor and middle class do not! A personal finance classic about financial literacy and independence.",
        "7222246",
    ),
    (
        "The Diary of a Young Girl",
        "Anne Frank",
        "biography",
        "Anne Frank's diary, written while she was in hiding with her family during the Nazi occupation of the Netherlands, is one of the most discussed books in the world.",
        "10290254",
    ),
]

# Open Library cover URL template (medium size)
COVER_URL = "https://covers.openlibrary.org/b/id/{cover_id}-M.jpg"


class Command(BaseCommand):
    help = "Seed the database with 20 famous free books and their cover images from Open Library."

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear all existing books before seeding.',
        )

    def handle(self, *args, **options):
        if options['clear']:
            Books.objects.all().delete()
            self.stdout.write(self.style.WARNING(">> Cleared all existing books."))

        # Ensure media/coverpage dir exists
        cover_dir = os.path.join(settings.MEDIA_ROOT, 'coverpage')
        os.makedirs(cover_dir, exist_ok=True)

        added = 0
        skipped = 0

        for title, author_name, genre, description, cover_id in BOOKS_DATA:
            # Skip if book already exists
            if Books.objects.filter(title=title).exists():
                self.stdout.write(f"  -- Skipping (already exists): {title}")
                skipped += 1
                continue

            # Download cover image
            cover_filename = f"seed_{cover_id}_{genre}.jpg"
            cover_path = os.path.join(cover_dir, cover_filename)
            cover_saved = False

            if not os.path.exists(cover_path):
                try:
                    url = COVER_URL.format(cover_id=cover_id)
                    self.stdout.write(f"  >> Downloading cover for: {title}")
                    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
                    with urllib.request.urlopen(req, timeout=10) as response:
                        with open(cover_path, 'wb') as f:
                            f.write(response.read())
                    cover_saved = True
                except Exception as e:
                    self.stdout.write(self.style.WARNING(f"     Cover download failed: {e}"))
                    cover_path = None
            else:
                cover_saved = True

            # Create book record
            book = Books(
                title=title,
                author=author_name,
                genre=genre,
                des=description,
                available_copies=5,
            )

            if cover_saved and cover_path and os.path.exists(cover_path):
                rel_path = f"coverpage/{cover_filename}"
                book.cover_pic = rel_path

            book.save()

            # Also create/ensure Author record exists
            Author.objects.get_or_create(
                user=author_name,
                defaults={'bio': f'Author of {title}', 'age': None}
            )

            self.stdout.write(self.style.SUCCESS(f"  [OK] Added: {title} ({genre})"))
            added += 1

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS(
            f"Done! Added {added} books, skipped {skipped} existing."
        ))
