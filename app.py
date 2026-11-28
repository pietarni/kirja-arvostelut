import re
import secrets
import sqlite3

from flask import Flask
from flask import abort, flash, redirect, render_template, request, session

import books
import config
import users

app = Flask(__name__)
app.secret_key = config.secret_key

def require_login():
    if "user_id" not in session:
        abort(403)

def check_csrf():
    if "csrf_token" not in request.form:
        abort(403)
    if request.form["csrf_token"] != session["csrf_token"]:
        abort(403)

def read_book_form():
    title = request.form["title"]
    author = request.form["author"]
    year = request.form["year"]
    description = request.form["description"]
    if not title or len(title) > 100:
        abort(403)
    if not author or len(author) > 100:
        abort(403)
    if not re.search("^[0-9]{1,4}$", year):
        abort(403)
    if len(description) > 5000:
        abort(403)
    return title, author, year, description

def read_book_classes():
    all_classes = books.get_all_classes()
    classes = []
    for entry in request.form.getlist("classes"):
        if not entry:
            continue
        parts = entry.split(":")
        if len(parts) != 2:
            abort(403)
        class_title, class_value = parts
        if class_value not in all_classes.get(class_title, []):
            abort(403)
        if class_title in [title for title, _ in classes]:
            abort(403)
        classes.append((class_title, class_value))
    return classes

@app.route("/")
def index():
    all_books = books.get_books()
    return render_template("index.html", books=all_books)

@app.route("/find_book")
def find_book():
    query = request.args.get("query")
    if query:
        results = books.find_books(query)
    else:
        query = ""
        results = []
    return render_template("find_book.html", query=query, results=results)

@app.route("/book/<int:book_id>")
def show_book(book_id):
    book = books.get_book(book_id)
    if not book:
        abort(404)
    classes = books.get_classes(book_id)
    reviews = books.get_reviews(book_id)
    review_stats = books.get_review_stats(book_id)
    return render_template("show_book.html", book=book, classes=classes,
                           reviews=reviews, review_stats=review_stats)

@app.route("/new_book")
def new_book():
    require_login()
    classes = books.get_all_classes()
    return render_template("new_book.html", classes=classes)

@app.route("/create_book", methods=["POST"])
def create_book():
    require_login()
    check_csrf()
    title, author, year, description = read_book_form()
    classes = read_book_classes()
    user_id = session["user_id"]
    book_id = books.add_book(title, author, year, description, user_id, classes)
    return redirect("/book/" + str(book_id))

@app.route("/create_review", methods=["POST"])
def create_review():
    require_login()
    check_csrf()
    book_id = request.form["book_id"]
    book = books.get_book(book_id)
    if not book:
        abort(404)

    grade = request.form["grade"]
    comment = request.form["comment"]
    if not re.search("^[1-5]$", grade):
        abort(403)
    if not comment or len(comment) > 1000:
        abort(403)

    user_id = session["user_id"]
    books.add_review(book_id, user_id, grade, comment)
    return redirect("/book/" + str(book_id))

@app.route("/edit_book/<int:book_id>")
def edit_book(book_id):
    require_login()
    book = books.get_book(book_id)
    if not book:
        abort(404)
    if book["user_id"] != session["user_id"]:
        abort(403)

    all_classes = books.get_all_classes()
    classes = {}
    for class_title, class_value in books.get_classes(book_id):
        classes[class_title] = class_value
    return render_template("edit_book.html", book=book,
                           all_classes=all_classes, classes=classes)

@app.route("/update_book", methods=["POST"])
def update_book():
    require_login()
    check_csrf()
    book_id = request.form["book_id"]
    book = books.get_book(book_id)
    if not book:
        abort(404)
    if book["user_id"] != session["user_id"]:
        abort(403)
    title, author, year, description = read_book_form()
    classes = read_book_classes()
    books.update_book(book_id, title, author, year, description, classes)
    return redirect("/book/" + str(book_id))

@app.route("/remove_book/<int:book_id>", methods=["GET", "POST"])
def remove_book(book_id):
    require_login()
    book = books.get_book(book_id)
    if not book:
        abort(404)
    if book["user_id"] != session["user_id"]:
        abort(403)

    if request.method == "GET":
        return render_template("remove_book.html", book=book)

    check_csrf()
    if "remove" in request.form:
        books.remove_book(book_id)
        return redirect("/")
    return redirect("/book/" + str(book_id))

@app.route("/user/<int:user_id>")
def show_user(user_id):
    user = users.get_user(user_id)
    if not user:
        abort(404)
    user_books = users.get_books(user_id)
    review_stats = users.get_review_stats(user_id)
    return render_template("show_user.html", user=user, books=user_books,
                           review_stats=review_stats)

@app.route("/register")
def register():
    return render_template("register.html")

@app.route("/create", methods=["POST"])
def create():
    username = request.form["username"]
    password1 = request.form["password1"]
    password2 = request.form["password2"]
    if not username or len(username) > 20:
        abort(403)
    if not password1 or len(password1) > 100:
        abort(403)
    if password1 != password2:
        flash("VIRHE: salasanat eivät ole samat")
        return redirect("/register")

    try:
        users.create_user(username, password1)
    except sqlite3.IntegrityError:
        flash("VIRHE: tunnus on jo varattu")
        return redirect("/register")

    flash("Tunnus luotu, voit nyt kirjautua sisään")
    return redirect("/login")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    username = request.form["username"]
    password = request.form["password"]

    user_id = users.check_login(username, password)
    if user_id:
        session["user_id"] = user_id
        session["username"] = username
        session["csrf_token"] = secrets.token_hex(16)
        return redirect("/")

    flash("VIRHE: väärä tunnus tai salasana")
    return redirect("/login")

@app.route("/logout")
def logout():
    if "user_id" in session:
        del session["user_id"]
        del session["username"]
    return redirect("/")
