from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
import random

app = Flask(__name__)
app.secret_key = "super-secret-key"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///books.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(200), nullable=False)

    def __repr__(self):
        return f"<Book {self.title}>"


def login_required():
    return session.get("logged_in")

@app.route("/")
def home():
    return render_template("home.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "admin":
            session["logged_in"] = True
            return redirect(url_for("books_page"))
        else:
            return "Wrong username or password"

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/books")
def books_page():
    if not login_required():
        return redirect(url_for("login"))

    books = Book.query.order_by(Book.title.asc()).all()
    return render_template("books.html", books=books)


@app.route("/add-book", methods=["GET", "POST"])
def add_book():
    if not login_required():
        return redirect(url_for("login"))

    if request.method == "POST":
        title = request.form["title"]
        author = request.form["author"]

        new_book = Book(title=title, author=author)
        db.session.add(new_book)
        db.session.commit()

        return redirect(url_for("books_page"))

    return render_template("add_book.html")


@app.route("/random")
def random_book():
    if not login_required():
        return redirect(url_for("login"))

    books = Book.query.all()
    if not books:
        return "Your book list is empty!"

    chosen_book = random.choice(books)
    return render_template("random.html", book=chosen_book)


if __name__ == "__main__":
    app.run(debug=True)
