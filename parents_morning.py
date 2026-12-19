"""The Parents' morning presenter: a full-screen page for the hall's big screen on a parents' morning.

One page: where each class teacher is this year (upstairs or downstairs, with directions, and the room), who isn't
in today, notices for parents, and the bake sale's prices in a small strip along the bottom. Nothing on it comes from the classrooms or students, so
it shows no student's details. Any signed-in member of staff can open it at /parents-morning (from Presenter on the admin menu); the figures are kept here, so changing a room
or a price is a change to the lists below.
"""
from flask import Blueprint, render_template

bp = Blueprint("parents_morning", __name__)

# Shown above the heading.
TERM = "Term 1"

# The senior staff, in small print at the bottom of the page.
STAFF = (
    ("Head Teacher", "Ustadh Adam"),
    ("Deputy Head Teacher", "Mawlana Zakariyya"),
    ("Lead Admin", "Ustadh Dahyim"),
)

# The staircase parents take to go upstairs: the one behind them as they read the screen (there are others).
STAIRS = "Take the stairs behind you"

# Teachers who aren't in today: their row says so.
ABSENT = {"Ustadh Ajmal"}

# Notices along the top of the page: the headline, then the rest.
NOTICES = (("Term 1 reports", "will be shared via email"),)

# Each part of the building: upstairs or downstairs, how to find it, and its rooms with the class teacher in each for
# the new year.
ROOMS = (
    ("Downstairs", "Exit corridor", (
        ("S18", "ICT", "Ustadh Ajmal"),
        ("S19", "", "Ustadh Hamza"),
        ("S20", "", "Ustadh Fawaaz"),
        ("S23", "", "Ustadha Sumayyah"),
    )),
    ("Downstairs", "Staff room corridor", (
        ("B30", "", "Ustadha Hannah"),
        ("B31", "", "Ustadha Nasrin"),
        ("Small ICT Room", "", "Ustadha Kawthar & Ustadha Samira"),
        ("Conference Room", "", "Ustadh Mustafa"),
    )),
    ("Upstairs", "then turn right at the top", (
        ("S26", "", "Ustadh Ibraheem"),
        ("S28", "", "Ustadh Rayaan"),
        ("S29", "", "Ustadh Riyad"),
    )),
    ("Upstairs", "then turn left at the top", (
        ("B33", "", "Ustadh Faeez"),
        ("B34", "", "Ustadha Ikra"),
        ("B35", "", "Ustadha Nusrat"),
        ("B36", "", "Ustadha Sophia"),
        ("B37", "", "Ustadha Thanisha"),
        ("B9", "", "Ustadh Sufyaan"),
        ("ICT", "", "Ustadha Hafsa"),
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
    return render_template("parents_morning.html", term=TERM, rooms=ROOMS, bake_sale=BAKE_SALE, stairs=STAIRS,
                           absent=ABSENT, notices=NOTICES, staff=STAFF)
