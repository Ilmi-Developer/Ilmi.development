"""The Parents' morning presenter: a full-screen page for the hall's big screen on a parents' morning.

One page: where each class teacher is this year (upstairs or downstairs, with directions, and the room), who isn't in
today, notices for parents, and the bake sale's prices in a small strip along the bottom. Nothing on it comes from the
classrooms or students, so it shows no student's details. Any signed-in member of staff can open it at /parents-morning
(from Presenter on the admin menu), and an admin can make a short link that opens it without signing in (see the end of
this file). The figures are kept here, so changing a room or a price is a change to the lists below.
"""
from datetime import datetime
from zoneinfo import ZoneInfo

from flask import Blueprint, abort, g, render_template, request

import auth
import schools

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
    ("Downstairs", "left", ("Corridor to your left",), (
        ("B30", "", "Ustadha Hannah"),
        ("B31", "", "Ustadha Nasrin"),
        ("Small ICT Room", "", "Ustadha Kawthar & Ustadha Samira"),
        ("Conference Room", "", "Ustadh Mustafa"),
    )),
    ("Downstairs", "right", ("Corridor to your right",), (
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
    return render()


def render():
    t = now()
    away = {who: line for who, (start, line) in ABSENT.items() if start is None or start <= t}
    later = {who: (int(start.timestamp() * 1000), line) for who, (start, line) in ABSENT.items()
             if start is not None and start > t}
    return render_template("parents_morning.html", term=TERM, rooms=ROOMS, bake_sale=BAKE_SALE,
                           away=away, later=later, notices=NOTICES, staff=STAFF)


def now():
    return datetime.now(LONDON)


# --- Short links: the page without signing in -----------------------------------------------------------------------
# An admin makes one on the Presenter admin page: /pm/<school number>.<8 random characters>, short enough to type or
# send. It opens this page and nothing else, signed in or not, until it is turned off. The page shows only the staff's
# names, rooms and prices, never a student; the 8 characters (48 random bits) are stored only as a SHA-256 hash.
SEEN_EVERY = 300  # record a link's last visit at most every 5 minutes


def links():
    """The links still turned on, oldest first, for the Presenter admin page."""
    with auth.db().transaction() as tx:
        return [dict(row) for row in tx.execute(
            "SELECT p.id, p.name, p.created_at, p.last_seen_at, u.name AS created_by FROM parents_links p "
            "LEFT JOIN users u ON u.id = p.created_by WHERE p.revoked_at IS NULL ORDER BY p.created_at").fetchall()]


@bp.get("/pm/<token>")
def link_page(token):
    if len(token) > 40:
        abort(404)
    t = auth.now()
    with auth.db().transaction() as tx:
        row = tx.execute("SELECT id, last_seen_at FROM parents_links WHERE token_hash = ? AND revoked_at IS NULL",
                         (auth.token_hash(token),)).fetchone()
        if row and t - (row["last_seen_at"] or 0) >= SEEN_EVERY:
            tx.execute("UPDATE parents_links SET last_seen_at = ? WHERE id = ?", (t, row["id"]))
    if not row:
        return auth.page("parents_off.html", 404)
    return render()


@bp.post("/admin/parents-morning/new")
@auth.admin_required
def admin_new_link():
    import tv  # tv.py lists these links on its admin page, so it imports this module first
    auth.check_form_token()
    name = " ".join(request.form.get("name", "").split())[:80] or "Parents' morning"
    token = schools.new_token(6)  # "1.Ab3dE9xQ": the school's number, then 8 characters
    with auth.db().transaction() as tx:
        link_id = tx.insert("INSERT INTO parents_links (name, token_hash, created_by, created_at) VALUES (?, ?, ?, ?)",
                            (name, auth.token_hash(token), g.user["id"], auth.now()))
        auth.audit(tx, "pm.created", detail={"link": link_id, "name": name})
    return tv.screens_page(notice=f"Short link made for {name}.", pm_link=auth.public_url("/pm/" + token), pm_for=name)


@bp.post("/admin/parents-morning/<int:link_id>/off")
@auth.admin_required
def admin_link_off(link_id):
    import tv
    auth.check_form_token()
    with auth.db().transaction() as tx:
        row = tx.execute("SELECT name FROM parents_links WHERE id = ? AND revoked_at IS NULL", (link_id,)).fetchone()
        if not row:
            abort(404)
        tx.execute("UPDATE parents_links SET revoked_at = ? WHERE id = ?", (auth.now(), link_id))
        auth.audit(tx, "pm.revoked", detail={"link": link_id, "name": row["name"]})
    return tv.screens_page(notice=f"Turned off the short link for {row['name']}. It stops working straight away.")
