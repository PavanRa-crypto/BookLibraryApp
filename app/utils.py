from flask import session


# -------------------- Retrieve Library --------------------
def get_library():
    """
    Returns the library stored in session.
    Ensures it is always a dictionary.
    """
    library = session.get("library")
    return library if isinstance(library, dict) else {}


# -------------------- Save Library --------------------
def save_library(library):
    """
    Saves the updated library to the session.
    """
    session["library"] = library


# -------------------- Add a Book --------------------
def add_book(book):
    """
    Adds a book to the user's library.
    Book structure:
    {
        "id": "...",
        "volumeInfo": {...}
    }
    """
    library = get_library()
    book_id = book.get("id")

    if not book_id:
        return  # Safety check: book must have an ID

    library[book_id] = {
        "book": book,
        "read": False
    }

    save_library(library)


# -------------------- Remove a Book --------------------
def remove_book(book_id):
    """
    Removes a book from library by ID.
    """
    library = get_library()

    if book_id in library:
        del library[book_id]

    save_library(library)


# -------------------- Mark Read / Unread --------------------
def mark_book(book_id, read=True):
    """
    Updates the read status of a book.
    """
    library = get_library()

    if book_id in library:
        library[book_id]["read"] = read

    save_library(library)
