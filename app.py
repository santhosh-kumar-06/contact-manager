import os
import re
import sqlite3
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, flash, g

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")

# Keep the database in /data when running in Docker; otherwise use the project folder.
DATA_DIR = Path(os.environ.get("DATA_DIR", Path(__file__).parent))
DATA_DIR.mkdir(parents=True, exist_ok=True)
DATABASE = DATA_DIR / "contacts.db"


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    with sqlite3.connect(DATABASE) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT
            )
        """)


def validate_contact(name, phone, email):
    if not name:
        return "Name is required."
    digits = re.sub(r"\D", "", phone)
    if not 10 <= len(digits) <= 15:
        return "Phone number must contain 10 to 15 digits."
    if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return "Please enter a valid email address."
    return None


@app.route("/")
def index():
    search = request.args.get("q", "").strip()
    db = get_db()
    if search:
        contacts = db.execute(
            "SELECT * FROM contacts WHERE name LIKE ? OR phone LIKE ? ORDER BY name",
            (f"%{search}%", f"%{search}%")
        ).fetchall()
    else:
        contacts = db.execute("SELECT * FROM contacts ORDER BY name").fetchall()
    total = db.execute("SELECT COUNT(*) FROM contacts").fetchone()[0]
    return render_template("index.html", contacts=contacts, total=total, search=search)


@app.route("/add", methods=["GET", "POST"])
def add_contact():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        error = validate_contact(name, phone, email)
        if error:
            flash(error, "error")
            return render_template("add.html", name=name, phone=phone, email=email)
        db = get_db()
        db.execute(
            "INSERT INTO contacts (name, phone, email) VALUES (?, ?, ?)",
            (name, phone, email)
        )
        db.commit()
        flash("Contact added successfully.", "success")
        return redirect(url_for("index"))
    return render_template("add.html")


@app.route("/edit/<int:contact_id>", methods=["GET", "POST"])
def edit_contact(contact_id):
    db = get_db()
    contact = db.execute("SELECT * FROM contacts WHERE id = ?", (contact_id,)).fetchone()
    if contact is None:
        flash("Contact not found.", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        error = validate_contact(name, phone, email)
        if error:
            flash(error, "error")
            return render_template("edit.html", contact={
                "id": contact_id, "name": name, "phone": phone, "email": email
            })
        db.execute(
            "UPDATE contacts SET name = ?, phone = ?, email = ? WHERE id = ?",
            (name, phone, email, contact_id)
        )
        db.commit()
        flash("Contact updated successfully.", "success")
        return redirect(url_for("index"))

    return render_template("edit.html", contact=contact)


@app.post("/delete/<int:contact_id>")
def delete_contact(contact_id):
    db = get_db()
    db.execute("DELETE FROM contacts WHERE id = ?", (contact_id,))
    db.commit()
    flash("Contact deleted.", "success")
    return redirect(url_for("index"))


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
