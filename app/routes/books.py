import sqlite3
import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.models.database import get_db_connection

books_bp = Blueprint('books', __name__)


@books_bp.route("/", methods=["GET"])
def index():
    search_query = request.args.get('search', '').strip()
    
    conn = get_db_connection()
    
    if search_query:
        # Search in both title and author (case-insensitive)
        books = conn.execute(
            "SELECT * FROM books WHERE title LIKE ? OR author LIKE ? ORDER BY title ASC",
            (f'%{search_query}%', f'%{search_query}%')
        ).fetchall()
    else:
        books = conn.execute("SELECT * FROM books ORDER BY title ASC").fetchall()
    
    conn.close()
    
    # Convert Row objects to dictionaries for easier template access
    books_list = [dict(book) for book in books]
    
    # Calculate unique authors (from all books, not just search results)
    conn = get_db_connection()
    all_books = conn.execute("SELECT author FROM books").fetchall()
    conn.close()
    unique_authors = len(set(book['author'] for book in all_books)) if all_books else 0
    
    # Calculate year span (from all books)
    conn = get_db_connection()
    all_years = conn.execute("SELECT year FROM books").fetchall()
    conn.close()
    years = [book['year'] for book in all_years] if all_years else []
    year_span = f"{min(years)} - {max(years)}" if years else "-"
    
    return render_template('index.html', 
                         books=books_list, 
                         unique_authors=unique_authors,
                         year_span=year_span,
                         search_query=search_query)


@books_bp.route("/add", methods=["GET", "POST"])
def add_book():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        year = request.form.get("year", "").strip()

        if not title or not author or not year:
            flash("All fields are required!", "error")
            return redirect(url_for("books.add_book"))

        try:
            year_int = int(year)
            conn = get_db_connection()
            conn.execute(
                "INSERT INTO books (title, author, year) VALUES (?, ?, ?)",
                (title, author, year_int),
            )
            conn.commit()
            conn.close()
            flash(f'Book "{title}" has been successfully added to your library!', 'success')
            return redirect(url_for("books.index"))
        except ValueError:
            flash("Please enter a valid year!", "error")
            return redirect(url_for("books.add_book"))
        except sqlite3.Error as e:
            print(f"Database error on add: {e}")
            flash("An error occurred while adding the book. Please try again.", "error")
            return redirect(url_for("books.add_book"))

    current_year = datetime.datetime.now().year
    return render_template('add_book.html', current_year=current_year)


@books_bp.route("/edit/<int:book_id>", methods=["GET", "POST"])
def edit_book(book_id):
    conn = get_db_connection()
    book = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()

    if book is None:
        conn.close()
        flash("Book not found!", "error")
        return redirect(url_for("books.index"))

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        year = request.form.get("year", "").strip()

        if not title or not author or not year:
            flash("All fields are required!", "error")
            return redirect(url_for("books.edit_book", book_id=book_id))

        try:
            year_int = int(year)
            conn.execute(
                "UPDATE books SET title = ?, author = ?, year = ? WHERE id = ?",
                (title, author, year_int, book_id),
            )
            conn.commit()
            conn.close()
            flash(f'Book "{title}" has been successfully updated!', 'success')
            return redirect(url_for("books.index"))
        except ValueError:
            flash("Please enter a valid year!", "error")
            return redirect(url_for("books.edit_book", book_id=book_id))
        except sqlite3.Error as e:
            print(f"Database error on edit: {e}")
            conn.close()
            flash("An error occurred while updating the book. Please try again.", "error")
            return redirect(url_for("books.edit_book", book_id=book_id))

    conn.close()
    current_year = datetime.datetime.now().year
    book_dict = dict(book)
    return render_template('edit_book.html', book=book_dict, current_year=current_year)


@books_bp.route("/delete/<int:book_id>", methods=["POST"])
def delete_book(book_id):
    conn = get_db_connection()
    # Get book title before deleting for flash message
    book = conn.execute("SELECT title FROM books WHERE id = ?", (book_id,)).fetchone()
    
    if book is None:
        conn.close()
        flash("Book not found!", "error")
        return redirect(url_for("books.index"))
    
    book_title = book['title']
    conn.execute("DELETE FROM books WHERE id = ?", (book_id,))
    conn.commit()
    conn.close()
    flash(f'Book "{book_title}" has been successfully deleted!', 'success')
    return redirect(url_for("books.index"))

