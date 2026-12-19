"""The Parents' morning presenter: a full-screen page for the hall's big screen on a parents' morning.

It plays two slides in turn: where each class teacher is this year (2026/27, by wing and room) and the bake sale's
prices. Nothing on it comes from the classrooms or students, so it shows no student's details. Any signed-in member of
staff can open it at /parents-morning (from Presenter on the admin menu); the figures are kept here, so changing a room
or a price is a change to the lists below.
"""
from flask import Blueprint, render_template

bp = Blueprint("parents_morning", __name__)

YEAR = "2026/27"

# Wing, where it is, and its rooms with the class teacher in each for the new year.
ROOMS = (
    ("S Wing downstairs", "Exit corridor", (
        ("S18", "ICT", "Br Ajmal"),
        ("S19", "", "Br Hamza"),
        ("S20", "", "Br Fawaaz"),
        ("S23", "", "Sr Sumayyah"),
    )),
    ("S Wing upstairs", "Low ceiling corridor", (
        ("S26", "", "Br Ibraheem"),
        ("S28", "", "Br Rayaan"),
        ("S29", "", "Br Riyad"),
    )),
    ("B Wing downstairs", "Staff room corridor", (
        ("B30", "", "Sr Hannah"),
        ("B31", "", "Sr Nasrin"),
        ("Library", "Qari Zayd Room", "Sr Kawthar & Sr Samira"),
        ("Conference Room", "", "Br Mustafa"),
    )),
    ("B Wing upstairs", "", (
        ("B33", "", "Br Faeez"),
        ("B34", "", "Sr Ikra"),
        ("B35", "", "Sr Nusrat"),
        ("B36", "", "Sr Sophia"),
        ("B37", "", "Sr Thanisha"),
        ("B9", "", "Br Sufyaan"),
        ("ICT", "", "Sr Hafsa"),
    )),
)

# The bake sale: item, price, and what the price is for.
BAKE_SALE = (
    ("Bottled Water", "50p", "each"),
    ("Cookies", "£1", "each"),
    ("Muffins", "£2", "each"),
    ("Croissants", "£1", "each"),
    ("Chocolate Dough Balls", "50p", "each"),
    ("Assorted Glazed Doughnuts", "£1.50", "each"),
    ("Carrot Cake", "£2", "per slice"),
    ("Black Forest Cake", "£2", "per slice"),
    ("Victoria Sponge", "£2", "per slice"),
)


@bp.get("/parents-morning")
def page():
    # server.py signs the visitor in first (this isn't a public path) and gives the page its script nonce.
    return render_template("parents_morning.html", year=YEAR, rooms=ROOMS, bake_sale=BAKE_SALE)
