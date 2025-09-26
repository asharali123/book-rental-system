import os
from werkzeug.utils import secure_filename
from flask import request,Blueprint, render_template, url_for, redirect, flash
from app import db, bcrypt, login_manager
from app.models import model
from flask_login import login_user, logout_user, current_user, login_required
from datetime import datetime

user_bp = Blueprint("user", __name__)

@user_bp.route("/addbook", methods=['GET','POST'])
@login_required
def add_book():
    if request.method == "POST":
        title = request.form.get("title")
        author = request.form.get("author")
        quantity = request.form.get("quantity")

        # check if book already exists
        existing_book = model.Book.query.filter_by(title=title, author=author).first()
        if existing_book:
            flash("This book already exists in the library!", "danger")
            return redirect(url_for("user.all_books"))
        

        image = request.files.get("image")
        path='app/static/uploads_img/' + secure_filename(image.filename)
        image.save(path)     

        # create new book
        new_book = model.Book(
            title=title,
            author=author,
            image=image.filename,
            quantity=quantity,
            availability=True
        )

        db.session.add(new_book)
        db.session.commit()
        flash("Book added successfully!", "success")
        return redirect(url_for("user.all_books"))
    return render_template("user/addbook.html")

@user_bp.route("/books")
@login_required
def all_books():
    books = model.Book.query.all()  # fetch all books from database
    print(books)
    return render_template("user/books.html", books=books)

@user_bp.route("/single-bookinfo")
@login_required
def single_bookinfo():
    book_id=request.args.get("book_id", type=int)
    print(book_id)
    book=model.Book.query.filter_by(id=book_id).first()
    return render_template("user/bookinfo.html", book=book)

@user_bp.route("/borrow-book", methods=["GET","POST"])
@login_required
def borrow_book():
    book_id = request.args.get("book_id", type=int)
    book = model.Book.query.get(book_id)

    if not book:
        flash("Book not found!", "danger")
        return redirect(url_for("user.all_books"))

    if book.quantity > 0:
        book.quantity -= 1
        if book.quantity == 0:
            book.availability = False

        # Create borrow record
        borrow = model.Borrow(user_id=current_user.id, book_id=book.id)
        db.session.add(borrow)

        db.session.commit()
        flash(f"You borrowed '{book.title}'.", "success")
    else:
        flash("This book is not available right now.", "warning")

    return redirect(url_for("user.all_books"))


@user_bp.route("/return-book", methods=["GET","POST"])
@login_required
def return_book():
    book_id = request.args.get("book_id", type=int)
    book = model.Book.query.get(book_id)

    if not book:
        flash("Book not found!", "danger")
        return redirect(url_for("user.all_books"))

    # Find active borrow record for this user & book
    borrow = model.Borrow.query.filter_by(
        user_id=current_user.id,
        book_id=book.id,
        returned=False
    ).first()

    if borrow:
        book.quantity += 1
        book.availability = True
        borrow.returned = True
        borrow.return_date = datetime.utcnow()

        db.session.commit()
        flash(f"You returned '{book.title}'.", "info")
    else:
        flash("You don't have this book to return.", "warning")

    return redirect(url_for("user.all_books"))

