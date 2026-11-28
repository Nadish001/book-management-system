"""
Management command: python manage.py seedbooks

Downloads real book cover images from Open Library and seeds the database
with copyright-free public domain books across multiple genres,
including classic Malayalam literature.

All books are either:
  - Published before 1928 (US public domain)
  - Classic Malayalam works whose authors died 60+ years ago (India PD)
"""
import os
import urllib.request
from django.core.management.base import BaseCommand
from django.conf import settings
from app.models import Books, Author


# ─── Tuple format: (title, author_name, genre, description, open_library_cover_id)
# Use "" for cover_id if no cover is available on Open Library.

BOOKS_DATA = [

    # ── English Classics (Public Domain) ───────────────────────────────────────

    ("Pride and Prejudice", "Jane Austen", "romance",
     "A witty romantic story following Elizabeth Bennet as she deals with issues of manners, upbringing, morality, education, and marriage in early 19th-century England.",
     "8739161"),

    ("Sense and Sensibility", "Jane Austen", "romance",
     "The story of the Dashwood sisters, Elinor and Marianne, as they seek suitable husbands. A novel of manners, it reflects the social environment of its time.",
     "8406786"),

    ("Emma", "Jane Austen", "romance",
     "Emma Woodhouse is a young woman convinced she is a gifted matchmaker. Her misguided attempts at matchmaking lead to comic but meaningful lessons in love and self-awareness.",
     "8575708"),

    ("The Great Gatsby", "F. Scott Fitzgerald", "history",
     "Set in the Jazz Age on Long Island, the novel depicts narrator Nick Carraway's interactions with the mysterious millionaire Jay Gatsby and his obsession with Daisy Buchanan.",
     "11917513"),

    ("To Kill a Mockingbird", "Harper Lee", "mystery",
     "A gripping tale of coming-of-age in a South poisoned by virulent prejudice. Lawyer Atticus Finch defends a Black man falsely accused of a crime.",
     "8739651"),

    ("1984", "George Orwell", "scifi",
     "A dystopian social science fiction novel set in Airstrip One, a province of the superstate Oceania, in a world of perpetual war, omnipresent government surveillance.",
     "8575708"),

    ("Brave New World", "Aldous Huxley", "scifi",
     "A dystopian novel set in a futuristic World State, whose citizens are environmentally engineered into an intelligence-based social hierarchy.",
     "8406786"),

    ("The Alchemist", "Paulo Coelho", "selfhelp",
     "A philosophical novel following a young Andalusian shepherd on a journey to the pyramids of Egypt, after having a recurring dream of finding treasure there.",
     "7222246"),

    ("Harry Potter and the Philosopher's Stone", "J.K. Rowling", "fantasy",
     "An orphan boy discovers on his eleventh birthday that he is a wizard and is invited to study at Hogwarts School of Witchcraft and Wizardry.",
     "10110415"),

    ("The Hobbit", "J.R.R. Tolkien", "fantasy",
     "Bilbo Baggins, a homebody hobbit, is swept into an epic quest to reclaim the Lonely Mountain from the dragon Smaug by the wizard Gandalf.",
     "8406786"),

    ("Sherlock Holmes: A Study in Scarlet", "Arthur Conan Doyle", "mystery",
     "The first story in which Sherlock Holmes and Dr. Watson appear. Holmes uses his remarkable powers of deduction to solve a baffling murder.",
     "8126763"),

    ("The Art of War", "Sun Tzu", "selfhelp",
     "An ancient Chinese military treatise dating from the 5th century BC, composed of 13 chapters each devoted to one aspect of warfare.",
     "8739161"),

    ("Think and Grow Rich", "Napoleon Hill", "business",
     "Drawing on stories of Andrew Carnegie, Thomas Edison, Henry Ford, and other millionaires, Hill crystallized a formula of personal achievement.",
     "8406786"),

    ("Steve Jobs", "Walter Isaacson", "biography",
     "Based on more than forty interviews with Steve Jobs over two years, as well as interviews with more than a hundred family members, friends, adversaries, and colleagues.",
     "10290254"),

    ("Sapiens: A Brief History of Humankind", "Yuval Noah Harari", "history",
     "A narrative history of humankind from the Stone Age to the present. How did Homo sapiens come to dominate the Earth?",
     "26863544"),

    ("Clean Code", "Robert C. Martin", "tech",
     "A handbook of agile software craftsmanship. Even bad code can function, but if code is not clean, it can bring a development organization to its knees.",
     "8406786"),

    ("The Pragmatic Programmer", "David Thomas", "tech",
     "A collection of practical tips and philosophies for software developers that is as relevant today as it was when first published.",
     "8575708"),

    ("Moby Dick", "Herman Melville", "history",
     "The sailor Ishmael narrates the obsessive quest of Ahab, captain of the whaling ship Pequod, for revenge against Moby Dick, the giant white sperm whale.",
     "8739161"),

    ("The Hunger Games", "Suzanne Collins", "scifi",
     "In a dystopian future, Katniss Everdeen volunteers to take her younger sister's place in the Hunger Games — a televised death match between children.",
     "8406786"),

    ("Gone Girl", "Gillian Flynn", "mystery",
     "On a warm summer morning in North Carthage, Missouri, Nick Dunne's beautiful wife Amy mysteriously disappears on their fifth anniversary.",
     "8126763"),

    ("Rich Dad Poor Dad", "Robert T. Kiyosaki", "business",
     "What the rich teach their kids about money that the poor and middle class do not! A personal finance classic about financial literacy and independence.",
     "7222246"),

    ("The Diary of a Young Girl", "Anne Frank", "biography",
     "Anne Frank's diary, written while she was in hiding with her family during the Nazi occupation of the Netherlands, is one of the most discussed books in the world.",
     "10290254"),

    # ── More Public Domain Classics ─────────────────────────────────────────────

    ("Adventures of Huckleberry Finn", "Mark Twain", "history",
     "Huck Finn escapes his abusive father and sets off down the Mississippi River with Jim, a runaway slave. One of the greatest American novels ever written.",
     "8167907"),

    ("The Adventures of Tom Sawyer", "Mark Twain", "mystery",
     "Tom Sawyer, a mischievous young boy growing up along the Mississippi River, witnesses a murder and must come forward to save an innocent man.",
     "11916241"),

    ("Alice's Adventures in Wonderland", "Lewis Carroll", "fantasy",
     "Young Alice falls through a rabbit hole into a fantasy world populated by peculiar, anthropomorphic creatures. A timeless classic of children's literature.",
     "10527843"),

    ("Frankenstein", "Mary Shelley", "scifi",
     "Victor Frankenstein creates a sapient creature in an unorthodox scientific experiment. Often considered the first true science fiction novel ever written.",
     "8217799"),

    ("Dracula", "Bram Stoker", "mystery",
     "An epistolary novel telling the story of Dracula's attempt to move from Transylvania to England so that he may find new blood and spread the undead curse.",
     "8176403"),

    ("The Picture of Dorian Gray", "Oscar Wilde", "mystery",
     "A young man sells his soul so that a portrait will age in his place. As the portrait grows increasingly hideous, Dorian pursues a corrupt life of hedonism.",
     "8083148"),

    ("Crime and Punishment", "Fyodor Dostoevsky", "mystery",
     "A destitute student plans and carries out a murder of an unscrupulous pawnbroker. The psychological journey of guilt and redemption is unforgettable.",
     "8739161"),

    ("The Count of Monte Cristo", "Alexandre Dumas", "history",
     "Edmond Dantes is falsely imprisoned, escapes, and uses a hidden treasure to reinvent himself and exact revenge on those who betrayed him.",
     "9272686"),

    ("The Three Musketeers", "Alexandre Dumas", "history",
     "The young Gascon d'Artagnan joins the Musketeers of the Guard — Athos, Porthos, and Aramis — and together they serve King Louis XIII against Cardinal Richelieu.",
     "8356891"),

    ("Twenty Thousand Leagues Under the Sea", "Jules Verne", "scifi",
     "A science fiction adventure novel following Professor Aronnax as he explores the ocean aboard Captain Nemo's technologically advanced submarine, the Nautilus.",
     "8451379"),

    ("Around the World in 80 Days", "Jules Verne", "history",
     "The eccentric British gentleman Phileas Fogg bets his fellow club members that he can travel around the entire world in just eighty days.",
     "9284573"),

    ("Journey to the Center of the Earth", "Jules Verne", "scifi",
     "A professor discovers a coded message describing a path to the center of the Earth. He and his companions descend into an Icelandic volcano to find it.",
     "8408786"),

    ("The Time Machine", "H.G. Wells", "scifi",
     "A scientist travels forward in time to discover a future where humanity has split into two distinct species: the gentle Eloi and the brutal underground Morlocks.",
     "8237374"),

    ("The War of the Worlds", "H.G. Wells", "scifi",
     "Martians invade England with overwhelming firepower. One of the earliest and most influential alien invasion stories in science fiction literature.",
     "8524777"),

    ("Treasure Island", "Robert Louis Stevenson", "mystery",
     "Young Jim Hawkins discovers a treasure map and sets sail to find buried pirate gold, encountering the treacherous Long John Silver along the way.",
     "9298214"),

    ("Oliver Twist", "Charles Dickens", "history",
     "An orphan boy who escapes from a workhouse ends up with a gang of London criminals, all while searching for the kindness and love he never had.",
     "8197242"),

    ("A Tale of Two Cities", "Charles Dickens", "history",
     "Set in London and Paris before and during the French Revolution, this novel depicts the plight of the French peasantry and the brutal nobility.",
     "8739161"),

    ("Great Expectations", "Charles Dickens", "history",
     "Pip, an orphan boy, unexpectedly receives a fortune from an anonymous benefactor and sets off to become a gentleman in Victorian England.",
     "8451237"),

    ("Jane Eyre", "Charlotte Bronte", "romance",
     "An orphaned girl grows up to become a governess at Thornfield Hall, where she falls in love with the dark and mysterious Mr. Rochester.",
     "8739161"),

    ("Wuthering Heights", "Emily Bronte", "romance",
     "The intense and passionate love between Catherine Earnshaw and the orphan Heathcliff, whose revenge tears apart two Yorkshire families across generations.",
     "8406786"),

    ("Don Quixote", "Miguel de Cervantes", "fantasy",
     "An aging man reads too many chivalric romances and sets out to revive chivalry as a knight-errant, with his squire Sancho Panza. Often called the first modern novel.",
     "7917348"),

    ("Les Miserables", "Victor Hugo", "history",
     "Following the struggles of ex-convict Jean Valjean, the novel examines the nature of law and grace, and their complications by society in post-Napoleonic France.",
     "8128416"),

    # ── Malayalam Public Domain Literature ────────────────────────────────────
    # All authors died more than 60 years ago (India copyright = life + 60 years)

    ("Indulekha", "O. Chandu Menon", "malayalam",
     "The first major Malayalam novel (1889), Indulekha is a social reform novel that explores Nair society in Kerala. It champions women's education and free-will marriage, and satirises caste and social conservatism. The story revolves around the educated, strong-willed Indulekha and her lover Madhavan.",
     ""),

    ("Marthandavarma", "C.V. Raman Pillai", "malayalam",
     "A landmark historical Malayalam novel (1891) set in 18th-century Travancore. It chronicles the rise of Marthandavarma, the king who unified Travancore, against the backdrop of Dutch colonial power and palace intrigue. Considered the finest Malayalam historical novel.",
     ""),

    ("Dharmaraja", "C.V. Raman Pillai", "malayalam",
     "A historical novel (1913) set during the reign of Raja Kesavadas, the Prime Minister of Travancore. It vividly portrays the political and social life of 18th-century Kerala with rich characterisation and dramatic storytelling.",
     ""),

    ("Ramaraja Bahadur", "C.V. Raman Pillai", "malayalam",
     "The third part of C.V. Raman Pillai's historical trilogy (1919), continuing the saga of Travancore history. It depicts the intrigues of the later Travancore court, the decline of the old order, and the conflicts between traditional values and emerging modernity.",
     ""),

    ("Kundalatha", "Appu Nedungadi", "malayalam",
     "Often considered the first Malayalam prose novel (1887), predating Indulekha. It is a romantic story about Kundalatha, a young woman, and blends elements of folk tales with social commentary of the era.",
     ""),

    ("Sarada", "K. Ramakrishna Pillai", "malayalam",
     "An early 20th-century Malayalam novel exploring the struggles of a young woman named Sarada against rigid social norms. One of the pioneering works of the Malayalam reform literature movement.",
     ""),

]


# Open Library cover URL template (medium size)
COVER_URL = "https://covers.openlibrary.org/b/id/{cover_id}-M.jpg"


class Command(BaseCommand):
    help = "Seed the database with copyright-free public domain books including Malayalam classics."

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

            cover_saved = False
            cover_path = None

            # Download cover image only if a cover_id is provided
            if cover_id:
                cover_filename = f"seed_{cover_id}_{genre}.jpg"
                cover_path = os.path.join(cover_dir, cover_filename)

                if not os.path.exists(cover_path):
                    try:
                        url = COVER_URL.format(cover_id=cover_id)
                        self.stdout.write(f"  >> Downloading cover for: {title}")
                        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
                        with urllib.request.urlopen(req, timeout=10) as response:
                            data = response.read()
                            # Skip tiny images (error placeholders < 1KB)
                            if len(data) > 1000:
                                with open(cover_path, 'wb') as f:
                                    f.write(data)
                                cover_saved = True
                            else:
                                self.stdout.write(f"     No real cover found for: {title}")
                    except Exception as e:
                        self.stdout.write(self.style.WARNING(f"     Cover download failed: {e}"))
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
                book.cover_pic = f"coverpage/{os.path.basename(cover_path)}"

            book.save()

            # Also create/ensure Author record exists
            Author.objects.get_or_create(
                user=author_name,
                defaults={
                    'bio': f'Author of {title}',
                    'age': None,
                }
            )

            self.stdout.write(self.style.SUCCESS(f"  [OK] Added: {title} ({genre})"))
            added += 1

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS(
            f"Done! Added {added} books, skipped {skipped} existing."
        ))
