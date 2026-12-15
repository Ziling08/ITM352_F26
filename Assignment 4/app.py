# Final Week Survival | ITM 352 F26 Assignment 4
# Ziyan He and Ziling He
# Flask routes and web application.


import csv
import io
import os
import secrets
import pandas as pd
from datetime import datetime, timedelta, timezone

from flask import Flask, Response, flash, redirect, render_template, request, session, url_for

# Import the functions for saving data and running the game.
import storage
from game import (CHARACTERS, PAYDAYS, get_ending, new_game, next_day, next_payday,
                  perform_activity, upgrade_game, validate_game, respond_encounter, attend_promise, stat_changes, get_bonus_endings, get_achievements)

# ----------------------------------------------------------------------
# Flask application settings
# ----------------------------------------------------------------------

# Create the Flask application.
app = Flask(__name__)
app.secret_key = secrets.token_hex(32)  
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024


#----------------------------------------------------------------------
# Request protection and template setup
#----------------------------------------------------------------------

@app.before_request
def prepare_request():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(24)

    if request.method == "POST":
        submitted = request.form.get("csrf_token", "")
        if not submitted.isascii() or not secrets.compare_digest(submitted, session["csrf_token"]):
            return render_template("error.html", message="This form has expired. Reload the page and try again."), 400

    protected = ["start", "create_character", "planner", "activity", "advance_day", "save", "results", "export_csv", "dismiss_recap", "encounter_response", "study_together", "result_chart"]
    if request.endpoint in protected and "username" not in session:
        return show_message("Please log in to continue.", "login")

    
@app.after_request
def keep_private_pages_uncached(response):
    if request.endpoint != "static":
        response.headers["Cache-Control"] = "no-store"
    return response

# Share character and payday data with all pages.
@app.context_processor
def shared_page_data():
    """Make character profiles and payday settings accessible in every template."""
    return {"characters": CHARACTERS, "paydays": PAYDAYS}


@app.template_filter("display_time")
def display_time(value):
    """Format saved UTC timestamps in Hawaii time before sending HTML to the browser."""
    if not value:
        return "Not saved yet"
    try:
        saved_time = datetime.fromisoformat(value)
    except (TypeError, ValueError):
        return "Unknown time"
    if saved_time.tzinfo is None:
        saved_time = saved_time.replace(tzinfo=timezone.utc)
    return saved_time.astimezone(timezone(timedelta(hours=-10))).strftime("%b %d, %I:%M %p HST")


@app.errorhandler(OSError)
def data_file_error(error):
    """Show file errors without replacing unreadable data with an empty save."""
    app.logger.error("Data file error: %s", error)
    return render_template("error.html", message="Your account or save file could not be read or saved. Check the data files before continuing; do not delete your existing progress."), 503

# Show a message and go to another page.
def show_message(message, page, category="error"):
    flash(message, category)
    return redirect(url_for(page))

# Load the current user's saved game.
def get_record():
    """Load the signed-in account only, then check the saved game structure."""
    record = storage.load_player(session["username"])
    if record["game"] is not None:
        upgrade_game(record["game"])
        validate_game(record["game"])
    return record


def current_form(game):
    # Make sure the same action is not processed twice.
    if game is None:
        return False
    if request.form.get("game_id") != game["game_id"]:
        return False
    return request.form.get("revision") == str(game["revision"])

# Get the game ID and version.
def game_version(game):
    if game is None:
        return ["", 0]
    return [game["game_id"], game["revision"]]

# Decide which page to show based on the game status.
def game_destination(game):
    if game is None:
        return "home"
    if game["finished"]:
        return "results"
    return "planner"

# ----------------------------------------------------------------------
# Home and account routes
# ----------------------------------------------------------------------

# Show the home page and any saved games.
@app.route("/")
def home():
    record = None
    if "username" in session:
        record = get_record()
    return render_template("index.html", record=record)

# Clear the old session and save the username.
def sign_in(username):
    session.clear()
    session["username"] = username

# Show the sign-up form or create a new account.
@app.route("/register", methods=["GET", "POST"])
def register():
    if "username" in session:
        return redirect(url_for("home"))
    username = ""
    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")
        confirmation = request.form.get("confirmation", "")
        error = storage.register_user(username, password, confirmation)
        if error:
            flash(error, "error")
        else:
            sign_in(username)
            return show_message("Your account is ready. Start your first game!", "home", "success")
    return render_template("auth.html", mode="register", username=username)

# Show the login form and check the username and password.
@app.route("/login", methods=["GET", "POST"])
def login():
    if "username" in session:
        return redirect(url_for("home"))
    username = ""
    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")
        if storage.authenticate_user(username, password):
            sign_in(username)
            return show_message("Welcome back! Your saved game is ready.", "home", "success")
        flash("Incorrect username or password.", "error")
    return render_template("auth.html", mode="login", username=username)

# Log out without deleting the saved game.
@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return show_message("You have logged out. Your progress is saved.", "home", "success")

# ----------------------------------------------------------------------
# Character selection and game setup
# ----------------------------------------------------------------------

@app.route("/start", methods=["POST"])
def start():
    """Show a selected character using a normal HTML form instead of JavaScript."""
    name = request.form.get("player_name", "").strip()
    if not 1 <= len(name) <= 24:
        return show_message("Please enter a player name with 1–24 characters.", "home")
    avatar = request.form.get("avatar", "female1")
    if avatar not in CHARACTERS:
        return show_message("Please select an available character.", "home")

    # Python prepares the preview text and the four starting-stat bar widths.
    profile = CHARACTERS[avatar]
    maximums = {"gpa": 4, "money": 300, "energy": 100, "happiness": 100}
    stat_widths = {}
    for stat, maximum in maximums.items():
        stat_widths[stat] = min(100, profile[stat] / maximum * 100)

    record = get_record()
    session["new_game_token"] = secrets.token_hex(16)
    session["replace_version"] = game_version(record["game"])
    return render_template("character.html", player_name=name,
                           selected_avatar=avatar, profile=profile, stat_widths=stat_widths,
                           replacing=record["game"] is not None and not record["game"]["finished"])

# AI assistance: ChatGPT helped add confirmation and version checks before replacing a save.
@app.route("/create_character", methods=["POST"])
def create_character():
    """Validate the selected profile and create a game without deleting history."""
    name = request.form.get("player_name", "").strip()
    avatar = request.form.get("avatar", "")
    if not 1 <= len(name) <= 24 or avatar not in CHARACTERS:
        return show_message("Please enter a valid name and select an available character.", "home")
    token = request.form.get("new_game_token", "")
    if not token or token != session.get("new_game_token"):
        return show_message("Please start a new game from the menu.", "home")

    with storage.FILE_LOCK:
        record = get_record()
        previous = record["game"]
        if game_version(previous) != session.get("replace_version"):
            return show_message("Your saved game changed in another tab. Start again from the menu.", "home")
        if previous and not previous["finished"] and request.form.get("replace_confirm") != "yes":
            return show_message("Confirm before replacing an unfinished game.", "home")
        record["game"] = new_game({"name": name, "avatar": avatar})
        storage.save_player(session["username"], record)
    session.pop("new_game_token", None)
    session.pop("replace_version", None)
    session.pop("study_focus", None)
    return show_message("Your new game is saved. Choose your first activity!", "planner", "success")

# ----------------------------------------------------------------------
# Daily planner and activities
# ----------------------------------------------------------------------

# Show the planner and today's stat changes.
@app.route("/planner")
def planner():
    record = get_record()
    game = record["game"]
    if game_destination(game) != "planner":
        return redirect(url_for(game_destination(game)))
    return render_template("planner.html", game=game, saved_at=record["updated_at"],
                           payday=next_payday(game),
                           selected_course=session.get("study_focus", "accounting"),
                           today_changes=stat_changes(game, game["day_start"]))

# Run the selected activity and save the changes.
@app.route("/activity", methods=["POST"])
def activity():
    with storage.FILE_LOCK:
        record = get_record()
        game = record["game"]
        if game is None or game["finished"]:
            return redirect(url_for(game_destination(game)))
        if not current_form(game):
            return show_message("That action was already processed or the page is out of date.", "planner")
        before = game["hours"]
        selected_course = request.form.get("course", "accounting")
        message = perform_activity(game, request.form.get("activity", ""), selected_course)
        if game["hours"] != before:
            # Remember the submitted course for the next page in this login session.
            if selected_course in game["courses"]:
                session["study_focus"] = selected_course
            game["revision"] += 1
            storage.save_player(session["username"], record)
            flash(message + " Progress saved.", "success")
        else:
            flash(message, "error")
    return redirect(url_for("planner"))


def add_history(record, game):
    # Do not add the same finished game twice.
    for result in record["history"]:
        if result["game_id"] == game["game_id"]:
            return

    result = {}
    for key in ["game_id", "character_type", "gpa", "money", "energy",
                "happiness", "daily_records", "courses", "unpaid_wages", "cat", "cat_name", "cat_days", "relationships", "promises"]:
        result[key] = game[key]
    result["player_name"] = game["character"]["name"]
    result["ending"] = get_ending(game)[0]
    result["finished_at"] = storage.current_time()
    record["history"].append(result)

# End the day and save the game.
@app.route("/next_day", methods=["POST"])
def advance_day():
    with storage.FILE_LOCK:
        record = get_record()
        game = record["game"]
        if game is None or game["finished"]:
            return redirect(url_for(game_destination(game)))
        if not current_form(game):
            return show_message("That day was already processed or the page is out of date.", "planner")
        if game["recap_pending"] or game["encounter"]:
            return show_message("Please respond to the popup first.", "planner")
        message = next_day(game)
        game["revision"] += 1

        if game["finished"]:
            add_history(record, game)
        storage.save_player(session["username"], record)
        flash(message, "success")
    return redirect(url_for(game_destination(game)))


# Close the daily report.
@app.route("/dismiss_recap", methods=["POST"])
def dismiss_recap():
    with storage.FILE_LOCK:
        record = get_record()
        game = record["game"]
        if game and current_form(game) and game["recap_pending"]:
            game["recap_pending"] = False
            game["revision"] += 1
            storage.save_player(session["username"], record)
    return redirect(url_for(game_destination(game)))


# ----------------------------------------------------------------------
# NPC invitations and study promises
# ----------------------------------------------------------------------

# AI assistance: ChatGPT helped connect the NPC popup, player message, and date negotiation to game.py.
# Handle invitations and cat adoption choices.
@app.route("/encounter", methods=["POST"])
def encounter_response():
    with storage.FILE_LOCK:
        record = get_record()
        game = record["game"]
        if not current_form(game):
            return show_message("This choice is out of date.", game_destination(game))
        # AI helped pass the player's optional reason to the NPC.
        success, message = respond_encounter(game, request.form.get("choice", ""),
                                             request.form.get("proposed_day", ""),
                                             request.form.get("cat_name", ""),
                                             request.form.get("reason", "").strip()[:200])
        if success:
            game["revision"] += 1
            storage.save_player(session["username"], record)
        flash(message, "success" if success else "error")
    return redirect(url_for(game_destination(game)))

# Attend the study session with a friend.
# AI assistance: ChatGPT helped connect the promise ID to the study action and save the result.
@app.route("/study_together", methods=["POST"])
def study_together():
    with storage.FILE_LOCK:
        record = get_record()
        game = record["game"]
        if not current_form(game):
            return show_message("This promise is out of date.", game_destination(game))
        success, message = attend_promise(game, request.form.get("promise_id", ""))
        if success:
            game["revision"] += 1
            storage.save_player(session["username"], record)
        flash(message, "success" if success else "error")
    return redirect(url_for(game_destination(game)))

# ----------------------------------------------------------------------
# Saving progress
# ----------------------------------------------------------------------

# Save the current game.
@app.route("/save", methods=["POST"])
def save():
    with storage.FILE_LOCK:
        record = get_record()
        game = record["game"]
        if game is not None and current_form(game):
            storage.save_player(session["username"], record)
            flash("Game saved. You can log out and continue later.", "success")
        else:
            flash("Open your current game before saving.", "error")
    return redirect(url_for(game_destination(game)))


# ----------------------------------------------------------------------
# Final results, charts and CSV export
# ----------------------------------------------------------------------

# Show the final results, charts, and achievements.
@app.route("/results")
def results():
    game = get_record()["game"]
    if game_destination(game) != "results":
        return redirect(url_for(game_destination(game)))

    title, description = get_ending(game)

    # Use Pandas to analyze the daily game records.
    df = pd.DataFrame(game["daily_records"])

    average_gpa = round(df["gpa"].mean(), 2)
    total_study = df["study_hours"].sum()
    total_wages = df["wages_paid"].sum()
    average_happiness = round(df["happiness"].mean(), 2)
    average_energy = round(df["energy"].mean(), 2)
    highest_gpa = df["gpa"].max()

    # Generate the final charts.
    from charts import chart_data_uri

    return render_template(
        "results.html",
        game=game,
        ending_title=title,
        ending_description=description,
        chart_image=chart_data_uri(game),
        bonus_endings=get_bonus_endings(game),
        achievements=get_achievements(game),
        average_gpa=average_gpa,
        total_study=total_study,
        total_wages=total_wages,
        average_happiness=average_happiness,
        average_energy=average_energy,
        highest_gpa=highest_gpa
    )

# AI assistance: ChatGPT helped restrict exports to the signed-in player and escape spreadsheet formula prefixes.
# Export the daily records to CSV.
@app.route("/export/<game_id>")
def export_csv(game_id):
    record = get_record()
    selected = None
    if record["game"] and record["game"]["game_id"] == game_id:
        selected = record["game"]
    else:
        for result in record["history"]:
            if result["game_id"] == game_id:
                selected = result
                break
    if selected is None:
        return render_template("error.html", message="That game is not available in your account."), 404
    output = io.StringIO()
    columns = ["day", "gpa", "money", "unpaid_wages", "wages_paid", "energy",
               "happiness", "study_hours", "accounting", "itm", "statistics",
               "cat", "cat_name", "friendship", "promises_kept", "promises_broken"]
    writer = csv.DictWriter(output, fieldnames=columns, extrasaction="ignore")
    writer.writeheader()
    for day in selected.get("daily_records", []):
        row = day.copy()
        name = row.get("cat_name", "")
        if name and name.startswith(("=", "+", "-", "@", "\t", "\r", "\n")):
            row["cat_name"] = "'" + name
        writer.writerow(row)
    # The download contains numeric daily records, not account credentials.
    return Response(output.getvalue(), mimetype="text/csv", headers={
        "Content-Disposition": "attachment; filename=final_week_daily_records.csv"
    })


# Show the chart for the current user's finished game.
@app.route("/result_chart")
def result_chart():
    game = get_record()["game"]
    if game_destination(game) != "results":
        return redirect(url_for(game_destination(game)))
    from charts import chart_image
    content, mime = chart_image(game)
    return Response(content, mimetype=mime)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5001")), debug=False)