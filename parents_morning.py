"""The Parents' morning presenter: a full-screen page for the hall's big screen on a parents' morning.

One page: where each class teacher is this year (upstairs or downstairs, with directions, and the room), who isn't
in today, notices for parents, and the bake sale's prices in a small strip along the bottom. Nothing on it comes from the classrooms or students, so
it shows no student's details. Any signed-in member of staff can open it at /parents-morning (from Presenter on the admin menu); the figures are kept here, so changing a room
or a price is a change to the lists below.
"""
from datetime import datetime
from zoneinfo import ZoneInfo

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

LONDON = ZoneInfo("Europe/London")

# Teachers who aren't in: their row is greyed out with this line under the name, from the given time (UK time) or, with
# no time, all day. A row due to change later today changes on the open screen at that time, without a reload.
ABSENT = {
    "Ustadh Ajmal": (None, "Unfortunately not in today"),
    "Ustadha Sumayyah": (datetime(2026, 12, 20, 11, 0, tzinfo=LONDON), "Unavailable for the rest of the morning"),
}

# Notices along the top of the page: the headline, then the rest.
NOTICES = (("Term 1 reports", "will be shared via email"),)

# Each part of the building: upstairs or downstairs, its icon (an arrow left or right, or the stairs), how to find it
# from where parents stand reading the screen, and its rooms with the class teacher in each for the new year. The stairs
# to take are the ones behind them as they read the screen (there are others).
STAIRS = "Take the stairs behind you"

ROOMS = (
    ("Downstairs", "left", ("Staff room corridor", "to your left"), (
        ("B30", "", "Ustadha Hannah"),
        ("B31", "", "Ustadha Nasrin"),
        ("Small ICT Room", "", "Ustadha Kawthar & Ustadha Samira"),
        ("Conference Room", "", "Ustadh Mustafa"),
    )),
    ("Downstairs", "right", ("Exit corridor", "to your right"), (
        ("S19", "", "Ustadh Hamza"),
        ("S20", "", "Ustadh Fawaaz"),
        ("S23", "", "Ustadha Sumayyah"),
    )),
    ("Upstairs", "stairs", (STAIRS, "then turn right at the top"), (
        ("S18", "ICT", "Ustadh Ajmal"),
        ("S26", "", "Ustadh Ibraheem"),
        ("S28", "", "Ustadh Rayaan"),
        ("S29", "", "Ustadh Riyad"),
    )),
    ("Upstairs", "stairs", (STAIRS, "then turn left at the top"), (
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
    t = now()
    away = {who: line for who, (start, line) in ABSENT.items() if start is None or start <= t}
    later = {who: (int(start.timestamp() * 1000), line) for who, (start, line) in ABSENT.items()
             if start is not None and start > t}
    return render_template("parents_morning.html", term=TERM, rooms=ROOMS, bake_sale=BAKE_SALE,
                           away=away, later=later, notices=NOTICES, staff=STAFF)


def now():
    return datetime.now(LONDON)
