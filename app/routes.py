from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from .api import search_books, get_book
from .utils import get_library, add_book, remove_book, mark_book

main = Blueprint('main', __name__, template_folder='templates')

API_KEY = None  # Optional Google Books API key


# -------------------- Home Page --------------------
@main.route("/", methods=["GET"])
def home():
    return render_template("index.html", title="Home")


# -------------------- Search Books --------------------
@main.route("/search", methods=["GET"])
def search():
    # Accept both ?query= and ?q=
    query = request.args.get("query") or request.args.get("q") or ""
    query = query.strip()

    page = int(request.args.get("page", 1))
    per_page = 10
    start_index = (page - 1) * per_page

    # If user enters empty input → message instead of blank results
    if query == "":
        return render_template(
            "search.html",
            title="Search",
            books=None,
            error="Type something to search.",
            query=query,
            page=1,
            total_items=0,
            per_page=10,
            next_page=None,
            prev_page=None
        )

    # Call API
    resp = search_books(query, API_KEY, start_index=start_index, max_results=per_page)

    books = []
    total_items = 0
    error = None

    # Found results
    if "items" in resp and len(resp["items"]) > 0:
        books = resp["items"]
        total_items = resp.get("totalItems", 0)
    else:
        error = "No books found."

    # Pagination buttons
    next_page = page + 1 if total_items > start_index + per_page else None
    prev_page = page - 1 if page > 1 else None

    return render_template(
        "search.html",
        title="Search",
        books=books,
        error=error,
        query=query,
        page=page,
        total_items=total_items,
        per_page=per_page,
        next_page=next_page,
        prev_page=prev_page
    )


# -------------------- Book Details --------------------
@main.route("/book/<book_id>")
def book_detail(book_id):
    book = get_book(book_id, API_KEY)

    if not book:
        flash("Book details not available. Please try again.", "warning")
        return redirect(url_for("main.home"))

    library = get_library()
    in_library = book_id in library
    read_status = library.get(book_id, {}).get("read", False)

    return render_template(
        "details.html",
        title="Book Details",
        book=book,
        in_library=in_library,
        read_status=read_status
    )


# -------------------- Add to Library --------------------
@main.route("/add/<book_id>")
def add_to_library(book_id):
    book = get_book(book_id, API_KEY)

    if not book:
        flash("Cannot add the book right now. Try again.", "danger")
    else:
        add_book(book)
        flash("Book added to your library.", "success")

    return redirect(url_for("main.book_detail", book_id=book_id))


# -------------------- Remove from Library --------------------
@main.route("/remove/<book_id>")
def remove_from_library(book_id):
    remove_book(book_id)
    flash("Book removed from your library.", "info")
    return redirect(url_for("main.library"))


# -------------------- Mark Read / Unread --------------------
@main.route("/mark/<book_id>")
def mark_read_unread(book_id):
    read = request.args.get("read")

    if read == "true":
        mark_book(book_id, True)
        flash("Book marked as Read.", "success")
    else:
        mark_book(book_id, False)
        flash("Book marked as Unread.", "info")

    return redirect(url_for("main.library"))


# -------------------- My Library --------------------
@main.route("/library")
def library():
    library = get_library()
    books = []
    read_count = 0

    for item in library.values():
        book = item["book"]
        read = item["read"]
        book["read"] = read
        books.append(book)

        if read:
            read_count += 1

    total_books = len(books)

    # Sorting options
    sort = request.args.get("sort")
    if sort == "read":
        books = sorted(books, key=lambda b: not b.get("read", False))  # Read first
    elif sort == "unread":
        books = sorted(books, key=lambda b: b.get("read", False))      # Unread first

    return render_template(
        "library.html",
        title="My Library",
        books=books,
        total_books=total_books,
        read_count=read_count,
        sort=sort
    )
