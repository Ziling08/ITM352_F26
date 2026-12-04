"""Game rules and state changes, separate from web routes and account storage."""

import json
import random
import uuid
from pathlib import Path

# Game settings
TOTAL_DAYS = 14
DAILY_HOURS = 8
EVENT_CHANCE = 0.40
PAYDAYS = [4, 7, 11, 14]

BASE_DIR = Path(__file__).resolve().parent

#Load the public character profiles from JSON.
def load_characters():
    with open(BASE_DIR / "static" / "characters.json", "r", encoding="utf-8") as file:
        return json.load(file)


CHARACTERS = load_characters()

with open(BASE_DIR / "data" / "courses.json", "r", encoding="utf-8") as file:
    COURSE_PROFILES = json.load(file)

# Basic activity settings
ACTIVITIES = {
    "study": {
        "gpa": 0.08,
        "energy": -20,
        "happiness": -5
    },
    "work": {
        "unpaid_wages": 40,
        "energy": -20,
        "happiness": -5
    },
    "rest": {
        "energy": 30,
        "happiness": 5
    },
    "socialize": {
        "happiness": 25,
        "money": -20,
        "energy": -5
    }
}

# Random events
RANDOM_EVENTS = [
    {
        "name": "Surprise Quiz",
        "message": "Your professor announced a surprise quiz.",
        "weight": 15,
        "changes": {"gpa": -0.15}
    },
    {
        "name": "Scholarship",
        "message": "You received a scholarship!",
        "weight": 5,
        "changes": {"money": 100}
    },
    {
        "name": "Unexpected Bill",
        "message": "An unexpected bill arrived.",
        "weight": 10,
        "changes": {"money": -80}
    },
    {
        "name": "Getting Sick",
        "message": "You got sick during finals.",
        "weight": 10,
        "changes": {"energy": -30, "happiness": -10}
    },
    {
        "name": "Extra Credit",
        "message": "Your professor awarded extra credit!",
        "weight": 10,
        "changes": {"gpa": 0.15}
    },
    {
        "name": "Friend's Birthday",
        "message": "You celebrated your friend's birthday.",
        "weight": 10,
        "changes": {"money": -30, "happiness": 20}
    },
    {
        "name": "Bad Exam Result",
        "message": "Your exam was harder than expected.",
        "weight": 10,
        "changes": {"gpa": -0.20, "happiness": -15}
    },
    {
        "name": "Free Coffee",
        "message": "Someone bought you a coffee!",
        "weight": 10,
        "changes": {"energy": 15}
    },
    {
        "name": "Assignment Deadline",
        "message": "An assignment is due sooner than expected.",
        "weight": 15,
        "changes": {"energy": -20, "happiness": -10}
    },
    {
        "name": "Lucky Day",
        "message": "Everything went well today!",
        "weight": 5,
        "changes": {"happiness": 25}
    }
]


# Get activity effects based on character
def get_activities(avatar):
    """Copy base activities and apply the selected character's JSON overrides."""
    activities = {}
    for name, changes in ACTIVITIES.items():
        activities[name] = changes.copy()

    overrides = CHARACTERS[avatar]["activity_overrides"]
    for activity, changes in overrides.items():
        for stat, value in changes.items():
            activities[activity][stat] = value
    return activities


def make_courses(current_day=1, finished=False):
    """Copy course settings and create an independent progress record for each game."""
    courses = {}
    for course_id, settings in COURSE_PROFILES.items():
        course = settings.copy()
        course["progress"] = 0
        course["assignment_status"] = "not_tracked" if settings["due_day"] < current_day or finished else "pending"
        course["exam_status"] = "not_tracked" if finished else "pending"
        courses[course_id] = course
    return courses


def upgrade_game(game):
    if not isinstance(game, dict):
        raise OSError("Invalid game save.")
    if game.get("schema_version") == 2:
        return
    if game.get("schema_version") != 1:
        raise OSError("Unsupported game save version.")

    try:
        avatar = game["character"]["avatar"]
        profile = CHARACTERS[avatar]
        work = game["activities"]["work"]
        game["unpaid_wages"] = 0
        game["paid_days"] = []
        game["study_gain"] = profile.get("study_progress", 15)
        game["ability"] = profile["ability"]
        game["courses"] = make_courses(game["day"], game["finished"])
        game["last_summary"] = []
        if "money" in work:
            work["unpaid_wages"] = work.pop("money")
        game["schema_version"] = 2
    except (KeyError, TypeError, AttributeError) as error:
        raise OSError("Invalid old game save.") from error


def next_payday(game):
    for day in PAYDAYS:
        if day >= game["day"] and day not in game["paid_days"]:
            return day
    return None

#Wages are paid on the next payday, if any, and added to the player's cash.
def pay_wages(game):
    if game["day"] not in PAYDAYS or game["day"] in game["paid_days"]:
        return 0
    amount = game["unpaid_wages"]
    game["money"] += amount
    game["unpaid_wages"] = 0
    game["paid_days"].append(game["day"])
    return amount

#Evaluate each assignment and final exam once, using that course's progress.
def check_deadlines(game):
    messages = []
    for course in game["courses"].values():
        if course["assignment_status"] == "pending" and game["day"] >= course["due_day"]:
            if course["progress"] >= course["target"]:
                course["assignment_status"] = "completed"
                game["gpa"] += 0.05
                messages.append(course["name"] + " assignment completed. GPA +0.05.")
            else:
                course["assignment_status"] = "missed"
                game["gpa"] -= 0.10
                messages.append(course["name"] + " assignment missed. GPA -0.10.")
        if course["exam_status"] == "pending" and game["day"] >= course["exam_day"]:
            if course["progress"] >= course["exam_target"]:
                course["exam_status"] = "ready"
                game["gpa"] += 0.10
                messages.append(course["name"] + " final prepared. GPA +0.10.")
            else:
                course["exam_status"] = "needs_review"
                game["gpa"] -= 0.20
                messages.append(course["name"] + " final needed more preparation. GPA -0.20.")
    return messages


# Create a new game
def new_game(character):
    """Create a game with a snapshot of the selected character's starting values."""

    avatar = character["avatar"]
    profile = CHARACTERS[avatar]

    starting_stats = {}
    for stat in ["gpa", "money", "energy", "happiness"]:
        starting_stats[stat] = profile[stat]
    return {
        "schema_version": 2,
        "game_id": uuid.uuid4().hex,
        "revision": 0,
        "daily_records": [],
        "unpaid_wages": 0,
        "paid_days": [],
        "study_gain": profile.get("study_progress", 15),
        "courses": make_courses(),
        "last_summary": [],
        "starting_stats": starting_stats,
        "negative_event_multiplier": profile["negative_event_multiplier"],
        "character": character,
        "character_type": profile["type"],
        "ability": profile["ability"],
        "day": 1,
        "hours": DAILY_HOURS,
        "gpa": profile["gpa"],
        "money": profile["money"],
        "energy": profile["energy"],
        "happiness": profile["happiness"],
        "study_hours": 0,
        "daily_expense": profile["daily_expense"],
        "activities": get_activities(avatar),
        "events": [],
        "finished": False
    }


# Keep statistics within their limits
def check_stats(game):
    """Keep GPA between 0 and 4, energy and happiness between 0 and 100, and cash nonnegative."""
    game["gpa"] = round(max(0, min(4.0, game["gpa"])), 2)
    game["energy"] = max(0, min(100, game["energy"]))
    game["happiness"] = max(0, min(100, game["happiness"]))
    game["money"] = max(0, game["money"])
    game["unpaid_wages"] = max(0, game["unpaid_wages"])


# Perform an activity
def perform_activity(game, activity, course_id="accounting"):
    """Validate the activity and resources before changing any values; return feedback."""
    if game["finished"]:
        return "The game has ended."
    if activity not in ACTIVITIES:
        return "Invalid activity."
    if activity == "study" and course_id not in game["courses"]:
        return "Please choose a valid course to study."
    if game["hours"] < 2:
        return "You have no hours left today."

    changes = game["activities"][activity]
    if game["energy"] + changes.get("energy", 0) < 0:
        return "You are too tired. Get some rest!"
    if game["money"] + changes.get("money", 0) < 0:
        return "You do not have enough money."
    for stat, change in changes.items():
        game[stat] += change
    if activity == "study":
        game["study_hours"] = game.get("study_hours", 0) + 2
        course = game["courses"][course_id]
        course["progress"] = min(100, course["progress"] + game["study_gain"])
    game["hours"] -= 2
    check_stats(game)
    if activity == "study":
        return f"Studied {course['name']}. Progress: {course['progress']}%."
    if activity == "work":
        return f"Shift completed. ${changes['unpaid_wages']} added to unpaid wages."
    return f"You completed {activity}!"


# Apply random event effects
def apply_event(game, event):
    """Apply one event and record the actual changes after character bonuses and limits."""

    effects = {}
    multiplier = game["negative_event_multiplier"]
    for stat, change in event["changes"].items():
        # Lucky Student special ability
        if change < 0 and multiplier != 1.0:
            change *= multiplier

            if stat == "gpa":
                change = round(change, 2)
            else:
                change = round(change)

        before = game[stat]
        game[stat] += change

        check_stats(game)

        effects[stat] = round(game[stat] - before, 2)
    game["events"].append({
        "name": event["name"],
        "message": event["message"],
        "changes": effects
    })


# Generate random events
def random_event(game):
    """Draw events only during daily settlement, so refreshing never rerolls an event."""
    game["events"] = []

    low_energy = game["energy"] < 25
    low_happiness = game["happiness"] < 30
    high_gpa = game["gpa"] >= 3.80
    low_money = game["money"] < 30
    if random.random() < EVENT_CHANCE:
        weights = []
        for candidate in RANDOM_EVENTS:
            weights.append(candidate["weight"])

        event = random.choices(
            RANDOM_EVENTS,
            weights=weights,
            k=1
        )[0]

        apply_event(game, event)
    # Low energy risk
    if low_energy and random.random() < 0.30:
        apply_event(game, {
            "name": "Exhaustion",
            "message": "Lack of rest made you sick.",
            "changes": {
                "energy": -20,
                "happiness": -10
            }
        })
    # Low happiness risk
    if low_happiness and random.random() < 0.25:
        apply_event(game, {
            "name": "Severe Stress",
            "message": "Stress affected your GPA.",
            "changes": {"gpa": -0.10}
        })
    # High GPA reward
    if high_gpa and random.random() < 0.10:
        apply_event(game, {
            "name": "Academic Award",
            "message": "Your excellent GPA earned you a reward!",
            "changes": {"money": 100}
        })
    # Financial risk
    if low_money and random.random() < 0.20:
        apply_event(game, {
            "name": "Financial Stress",
            "message": "Financial problems affected your happiness.",
            "changes": {"happiness": -15}
        })


# Move to the next day
def next_day(game):
    if game["finished"]:
        return "The game has ended."

    messages = []
    # Wages arrive before living expenses are deducted on a payday.
    wages_paid = pay_wages(game)
    if wages_paid:
        messages.append(f"Payday! ${wages_paid} transferred to your cash.")
    # Daily academic pressure
    game["gpa"] -= 0.05
    # No studying penalty
    if game.get("study_hours", 0) == 0:
        game["gpa"] -= 0.15

        messages.append(
            "You forgot to study! GPA -0.15."
        )
    # Low energy penalty
    if game["energy"] < 25:
        game["gpa"] -= 0.10

        messages.append(
            "You are exhausted! GPA -0.10."
        )
    # Daily stress
    game["happiness"] -= 10
    # Character-specific living expenses
    expense = game["daily_expense"]
    if game["money"] < expense:
        game["happiness"] -= 15

        messages.append(
            "You cannot afford your living expenses!"
        )
    game["money"] -= expense
    messages.append(
        f"Daily expenses: ${expense}."
    )
    # Low happiness penalty
    if game["happiness"] < 30:
        game["gpa"] -= 0.05

        messages.append(
            "Stress affected your GPA."
        )
    messages.extend(check_deadlines(game))
    check_stats(game)
    # Random events
    random_event(game)
    # Overnight recovery
    game["energy"] += 10
    check_stats(game)
    game["last_summary"] = messages
    game["daily_records"].append({
        "day": game["day"], "gpa": game["gpa"], "money": game["money"],
        "energy": game["energy"], "happiness": game["happiness"],
        "study_hours": game["study_hours"], "events": game["events"].copy(),
        "unpaid_wages": game["unpaid_wages"], "wages_paid": wages_paid,
        "accounting": game["courses"]["accounting"]["progress"],
        "itm": game["courses"]["itm"]["progress"],
        "statistics": game["courses"]["statistics"]["progress"],
    })
    # Finish the game
    if game["day"] >= TOTAL_DAYS:
        game["finished"] = True

        return "Your 14-day journey is complete. Your results have been saved."
    # Start a new day
    game["day"] += 1
    game["hours"] = DAILY_HOURS
    game["study_hours"] = 0
    return f"Day {game['day'] - 1} complete. You are ready for Day {game['day']}."

#check that a game save is valid and complete, with all required fields and reasonable values.
def validate_game(game):
    if not isinstance(game, dict) or game.get("schema_version") != 2:
        raise OSError("Unsupported game save version.")

    try:
        avatar = game["character"]["avatar"]
        if avatar not in CHARACTERS or not isinstance(game["character"]["name"], str) or not game["character"]["name"].strip():
            raise ValueError("Invalid character")
        required = ["game_id", "revision", "day", "hours", "study_hours",
                    "gpa", "money", "energy", "happiness", "unpaid_wages",
                    "paid_days", "study_gain", "courses", "last_summary",
                    "starting_stats", "negative_event_multiplier", "character_type",
                    "ability", "daily_expense", "activities", "events",
                    "daily_records", "finished"]
        for key in required:
            if key not in game:
                raise ValueError("Missing " + key)

        for key in ["game_id", "character_type", "ability"]:
            if not isinstance(game[key], str) or not game[key]:
                raise ValueError("Invalid " + key)
        limits = {"gpa": 4, "energy": 100, "happiness": 100}
        for stat, maximum in limits.items():
            if type(game[stat]) not in (int, float) or not 0 <= game[stat] <= maximum:
                raise ValueError("Invalid " + stat)
        for stat in ["money", "unpaid_wages", "daily_expense", "negative_event_multiplier"]:
            if type(game[stat]) not in (int, float) or not 0 <= game[stat] < float("inf"):
                raise ValueError("Invalid " + stat)
        counters = {"day": (1, TOTAL_DAYS), "hours": (0, DAILY_HOURS),
                    "study_hours": (0, DAILY_HOURS), "study_gain": (1, 100),
                    "revision": (0, float("inf"))}
        for key, (low, high) in counters.items():
            if type(game[key]) is not int or not low <= game[key] <= high:
                raise ValueError("Invalid " + key)
        if not isinstance(game["finished"], bool):
            raise ValueError("Invalid game status")
        for key in ["events", "daily_records", "paid_days", "last_summary"]:
            if not isinstance(game[key], list):
                raise ValueError("Invalid " + key)
        for day in game["paid_days"]:
            if type(day) is not int or day not in PAYDAYS:
                raise ValueError("Invalid payday")
        for stat in ["gpa", "money", "energy", "happiness"]:
            if type(game["starting_stats"][stat]) not in (int, float):
                raise ValueError("Invalid starting stat")
        if set(game["courses"]) != set(COURSE_PROFILES):
            raise ValueError("Invalid course list")
        for course in game["courses"].values():
            for key in ["name", "code", "color", "assignment", "due_day", "target",
                        "exam_day", "exam_target", "assignment_status", "exam_status"]:
                if key not in course:
                    raise ValueError("Missing course field: " + key)
            for key in ["progress", "target", "exam_target"]:
                if type(course[key]) is not int or not 0 <= course[key] <= 100:
                    raise ValueError("Invalid course progress")
            for key in ["due_day", "exam_day"]:
                if type(course[key]) is not int or not 1 <= course[key] <= TOTAL_DAYS:
                    raise ValueError("Invalid course date")
            if course["assignment_status"] not in ["pending", "completed", "missed", "not_tracked"]:
                raise ValueError("Invalid assignment status")
            if course["exam_status"] not in ["pending", "ready", "needs_review", "not_tracked"]:
                raise ValueError("Invalid exam status")
        if set(game["activities"]) != set(ACTIVITIES):
            raise ValueError("Invalid activities")
        for changes in game["activities"].values():
            if not isinstance(changes, dict):
                raise ValueError("Invalid activity effects")
            for stat, amount in changes.items():
                if stat not in ["gpa", "money", "energy", "happiness", "unpaid_wages"] or type(amount) not in (int, float) or not -float("inf") < amount < float("inf"):
                    raise ValueError("Invalid activity change")
    except (KeyError, TypeError, ValueError, AttributeError) as error:
        raise OSError("Invalid game save: " + str(error)) from error

#ending determination based on final stats
def get_ending(game):
    if game["gpa"] >= 3.8 and game["energy"] >= 70 and game["happiness"] >= 80 and game["money"] >= 200:
        return "THE PERFECT STUDENT", "You balanced every part of college life."
    if game["gpa"] >= 3.5 and game["energy"] >= 50 and game["happiness"] >= 60 and game["money"] >= 100:
        return "THE BALANCED STUDENT", "You balanced school, work, health, and your social life."
    if game["gpa"] < 2.0:
        return "THE ACADEMIC CRISIS", "Your grades suffered. Try studying more consistently."
    if game["energy"] < 25:
        return "THE BURNED-OUT STUDENT", "You pushed yourself too hard. Make time to rest."
    if game["money"] < 30:
        return "THE BROKE STUDENT", "You finished finals, but struggled with living expenses."
    if game["happiness"] < 30:
        return "THE STRESSED STUDENT", "Make more time for yourself and your friends."
    if game["gpa"] >= 3.8:
        return "THE ACADEMIC STAR", "Your dedication to studying paid off."
    if game["money"] >= 500:
        return "THE MONEY MASTER", "You earned and saved money during finals."
    if game["happiness"] >= 85:
        return "THE HAPPY STUDENT", "You stayed positive through a stressful finals season."
    if game["energy"] >= 90:
        return "THE HEALTHY STUDENT", "You took care of your physical well-being."
    return "THE FINALS SURVIVOR", "You made it through finals. Every decision was a learning experience."

