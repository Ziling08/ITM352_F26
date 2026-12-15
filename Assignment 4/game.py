#Game rules and player stats.
#Ziyan He and Ziling He
#ITM352 F26 Assignment 4

import json
import random
import uuid
from pathlib import Path
from npc import npc_reply

# Game settings
TOTAL_DAYS = 14
DAILY_HOURS = 8
GOOD_EVENT_CHANCE = 0.35
CAT_COST = 10
CAT_HAPPINESS = 12
ASSIGNMENT_BONUS = 0.08
STAT_NAMES = ["gpa", "money", "energy", "happiness", "unpaid_wages"]
FRIENDS = {"Sophia": "accounting", "Alex": "itm", "Jamie": "statistics"}
PAYDAYS = [4, 7, 11, 14]

BASE_DIR = Path(__file__).resolve().parent

# Load character data from JSON.
def load_characters():
    with open(BASE_DIR / "static" / "characters.json", "r", encoding="utf-8") as file:
        return json.load(file)


CHARACTERS = load_characters()

# Load course data from JSON.
# Support both the old and new course file locations.
COURSES_FILE = BASE_DIR / "static" / "courses.json"
if not COURSES_FILE.exists():
    COURSES_FILE = BASE_DIR / "data" / "courses.json"
with open(COURSES_FILE, "r", encoding="utf-8") as file:
    COURSE_PROFILES = json.load(file)

# Stat changes for each activity.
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


# More random events to make each game different.
RANDOM_EVENTS += [
    {"name": "Cancelled Class", "message": "Your professor cancelled class. You finally got a break!", "weight": 10, "changes": {"energy": 15, "happiness": 8}},
    {"name": "Free Campus Lunch", "message": "A campus club gave you a free lunch and a gift card.", "weight": 10, "changes": {"money": 20, "happiness": 10}},
    {"name": "Helpful Classmate", "message": "A classmate shared excellent review notes.", "weight": 10, "changes": {"gpa": 0.08, "happiness": 5}},
    {"name": "Unexpected Tip", "message": "A customer left you a generous tip!", "weight": 8, "changes": {"money": 35}},
    {"name": "Printer Disaster", "message": "The library printer ate your last-minute assignment.", "weight": 10, "changes": {"money": -8, "happiness": -12}},
    {"name": "Laptop Crash", "message": "Your laptop froze before you saved your notes.", "weight": 8, "changes": {"energy": -15, "happiness": -12}},
    {"name": "Missed the Bus", "message": "You missed the bus and had to pay for a ride.", "weight": 10, "changes": {"money": -18, "energy": -8}},
    {"name": "Rainy Campus", "message": "You forgot your umbrella on a rainy day.", "weight": 8, "changes": {"happiness": -8, "energy": -5}},
    {"name": "Free Boba", "message": "Your friend surprised you with boba!", "weight": 10, "changes": {"happiness": 15}},
    {"name": "Group Project Trouble", "message": "A teammate forgot to finish their part.", "weight": 8, "changes": {"energy": -10, "happiness": -10}},
]

# Events that can happen after adopting a cat.
CAT_EVENTS = [
    {"name": "Cat on Your Notes", "message": "{cat} knocked your notes off the desk, then looked adorable.", "changes": {"energy": -5, "happiness": 8}},
    {"name": "Lap Nap", "message": "{cat} fell asleep on your lap while you studied.", "changes": {"happiness": 10}},
    {"name": "Vet Checkup", "message": "{cat} needed a routine vet checkup.", "changes": {"money": -20}},
    {"name": "Viral Cat Photo", "message": "Everyone loved your photo of {cat}!", "changes": {"happiness": 15}},
]

# ----------------------------------------------------------------------
# Character profiles and game setup
# ----------------------------------------------------------------------

# Get the activity values for the selected character.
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

# Update older saved games.
def upgrade_game(game):
    if not isinstance(game, dict):
        raise OSError("Invalid game save.")
    if game.get("schema_version") == 2:
        add_new_fields(game)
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
        add_new_fields(game)
    except (KeyError, TypeError, AttributeError) as error:
        raise OSError("Invalid old game save.") from error

# Find the next payday that has not been paid yet.
def next_payday(game):
    for day in PAYDAYS:
        if day >= game["day"] and day not in game["paid_days"]:
            return day
    return None

# Add wages to cash on payday.
def pay_wages(game):
    if game["day"] not in PAYDAYS or game["day"] in game["paid_days"]:
        return 0
    amount = game["unpaid_wages"]
    game["money"] += amount
    game["unpaid_wages"] = 0
    game["paid_days"].append(game["day"])
    return amount

# Check if the assignment is finished.
# Give the GPA bonus only once.
def complete_assignment(game, course):
    if course["assignment_status"] == "pending" and game["day"] <= course["due_day"] and course["progress"] >= course["target"]:
        course["assignment_status"] = "completed"
        check_stats(game)
        before = game["gpa"]
        game["gpa"] = round(min(4.0, game["gpa"] + ASSIGNMENT_BONUS), 2)
        reward = round(game["gpa"] - before, 2)
        return f"{course['name']} assignment completed! GPA +{reward:.2f}."
    return ""

# Check assignments and finals when they are due.
def check_deadlines(game):
    messages = []
    for course in game["courses"].values():
        if course["assignment_status"] == "pending" and game["day"] >= course["due_day"]:
            if course["progress"] >= course["target"]:
                course["assignment_status"] = "completed"
                game["gpa"] += ASSIGNMENT_BONUS
                messages.append(course["name"] + " assignment completed. GPA +0.08 before limits.")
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
    game = {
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
    add_new_fields(game)
    return game


# Keep statistics within their limits
def check_stats(game):
    """Keep GPA between 0 and 4, energy and happiness between 0 and 100, and cash nonnegative."""
    game["gpa"] = round(max(0, min(4.0, game["gpa"])), 2)
    game["energy"] = max(0, min(100, game["energy"]))
    game["happiness"] = max(0, min(100, game["happiness"]))
    game["money"] = max(0, game["money"])
    game["unpaid_wages"] = max(0, game["unpaid_wages"])


# Perform the selected activity.
def perform_activity(game, activity, course_id="accounting"):
    """Validate the activity and resources before changing any values; return feedback."""
    if game["finished"]:
        return "The game has ended."
    if game["recap_pending"] or game["encounter"]:
        return "Please respond to the popup first."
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
    before = stat_snapshot(game)
    for stat, change in changes.items():
        game[stat] += change
    assignment_message = ""
    if activity == "study":
        game["study_hours"] = game.get("study_hours", 0) + 2
        course = game["courses"][course_id]
        gain = game["study_gain"]
        course["progress"] = min(100, course["progress"] + gain)
        assignment_message = complete_assignment(game, course)
    game["hours"] -= 2
    check_stats(game)
    game["last_action"] = {"name": activity.replace("_", " ").title(), "changes": stat_changes(game, before), "assignment": assignment_message}
    if activity == "study":
        return f"Studied {course['name']}. Progress: {course['progress']}%. " + assignment_message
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
        "changes": effects,
        "tone": "negative" if any(change < 0 for change in event["changes"].values()) else "positive" if event["changes"] else "neutral"
    })


# Choose random events.
def random_event(game):
    """Draw events only during daily settlement, so refreshing never rerolls an event."""
    game["events"] = []

    low_energy = game["energy"] < 25
    low_happiness = game["happiness"] < 30
    high_gpa = game["gpa"] >= 3.80
    low_money = game["money"] < 30
    # Choose one daily event. The Lucky Student gets good events more often.
    good_events = []
    other_events = [{"name": "Quiet Campus Day", "message": "Nothing unusual happened today.",
                     "weight": 35, "changes": {}}]
    for candidate in RANDOM_EVENTS:
        if candidate["changes"] and all(change > 0 for change in candidate["changes"].values()):
            good_events.append(candidate)
        else:
            other_events.append(candidate)
    pool = good_events if random.random() < game["good_event_chance"] else other_events
    weights = [event["weight"] for event in pool]
    event = random.choices(pool, weights=weights, k=1)[0]
    apply_event(game, event)
    # Chance of getting sick when energy is low.
    if low_energy and random.random() < 0.30:
        apply_event(game, {
            "name": "Exhaustion",
            "message": "Lack of rest made you sick.",
            "changes": {
                "energy": -20,
                "happiness": -10
            }
        })
    # Chance of stress when happiness is low.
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

    # A pet event is separate from the general event and only happens after adoption.
    if game["cat"] and random.random() < 0.30:
        event = random.choice(CAT_EVENTS).copy()
        event["message"] = event["message"].format(cat=game["cat_name"])
        apply_event(game, event)

# Add new fields to old saves.
def add_new_fields(game):
    game.setdefault("recap_pending", False)
    game.setdefault("encounter", None)
    game.setdefault("cat", False)
    game.setdefault("cat_offered", False)
    game.setdefault("cat_days", 0)
    game.setdefault("cat_name", "Mochi" if game["cat"] else "")
    game.setdefault("relationships", {name: 50 for name in FRIENDS})
    game.setdefault("promises", [])
    # Save recent NPC conversations separately for each friend.
    game.setdefault("npc_history", {})
    for friend in FRIENDS:
        game["npc_history"].setdefault(friend, [])
    # Keep the friendship and promises when opening an older save.
    if "Mia" in game["relationships"]:
        game["relationships"]["Sophia"] = game["relationships"].pop("Mia")
    for promise in game["promises"]:
        if promise["friend"] == "Mia":
            promise["friend"] = "Sophia"
    if game["encounter"] and game["encounter"].get("friend") == "Mia":
        game["encounter"]["friend"] = "Sophia"
    # Remove the old activity from saved games.
    game["activities"].pop("all_nighter", None)
    game.setdefault("last_action", None)
    game.setdefault("daily_change", {})
    if "day_start" not in game:
        previous = game["daily_records"][-1] if game["daily_records"] else game["starting_stats"]
        game["day_start"] = {stat: previous.get(stat, game[stat]) for stat in STAT_NAMES}
    game["good_event_chance"] = 0.70 if game["character"]["avatar"] == "male2" else GOOD_EVENT_CHANCE
    if game["character"]["avatar"] == "male2":
        game["negative_event_multiplier"] = 1.0
        game["ability"] = CHARACTERS["male2"]["ability"]


# Save the current stats for comparison.
def stat_snapshot(game):
    return {stat: game[stat] for stat in STAT_NAMES}

# Compare the current stats with the previous stats.
def stat_changes(game, before):
    return {stat: round(game[stat] - before[stat], 2) for stat in STAT_NAMES}


# ----------------------------------------------------------------------
# Friends, invitations and promise states
# ----------------------------------------------------------------------

# Keep friendship scores between 0 and 100.
def relationship_change(game, friend, amount):
    game["relationships"][friend] = max(0, min(100, game["relationships"][friend] + amount))


# AI helped connect NPC dialogue and negotiation to our friend system.
# Choose when friends send invitations or the cat appears.
def make_encounter(game):
    day = game["day"]
    if not game["cat_offered"] and 3 <= day <= 8:
        if day == 8 or random.random() < 0.25:
            game["cat_offered"] = True
            game["encounter"] = {"type": "cat"}
            return
    if day in [2, 5, 8, 11, 13]:
        # Do not make a second promise with the same friend while one is pending.
        busy = [p["friend"] for p in game["promises"] if p["status"] == "pending"]
        available = [friend for friend in FRIENDS if friend not in busy]
        if available:
            friend = random.choice(available)
            course = game["courses"][FRIENDS[friend]]
            dialogue = npc_reply(game, friend, "Invite the player to study today.",
                                 f"Hey! Want to review {course['name']} together today?")
            game["encounter"] = {"type": "invite", "friend": friend,
                                 "course": FRIENDS[friend], "dialogue": dialogue}

# AI assistance: ChatGPT helped apply FSM rules to negotiation and prevent invalid promises.
# Handle cat adoption and study invitations.
def respond_encounter(game, choice, proposed_day="", cat_name="", reason=""):
    encounter = game["encounter"]
    if game["finished"] or game["recap_pending"] or not encounter:
        return False, "There is no invitation to respond to."
    if encounter["type"] == "cat":
        if choice not in ["adopt", "decline"]:
            return False, "Please choose whether to adopt the cat."
        if choice == "adopt":
            cat_name = cat_name.strip() or "Mochi"
            if len(cat_name) > 20 or not cat_name.isprintable():
                return False, "Please enter a cat name with 1–20 printable characters."
            game["cat_name"] = cat_name
            game["cat"] = True
            message = f"You adopted {cat_name}! Cat care starts tonight."
        else:
            game["cat"] = False
            game["cat_name"] = ""
            message = "You helped the cat find a safe home."
    else:
        friend = encounter["friend"]
        if choice == "decline":
            relationship_change(game, friend, -5)
            reply = npc_reply(game, friend, "The player declined the invitation. Friendship decreased by 5.",
                              "No worries, maybe another time.", reason)
            message = f"{friend}: {reply} (Friendship -5.)"
        elif choice in ["accept", "negotiate"]:
            day = game["day"]
            if choice == "negotiate":
                try:
                    day = int(proposed_day)
                except (TypeError, ValueError):
                    return False, "Choose another day."
                if not game["day"] < day <= min(TOTAL_DAYS, game["day"] + 3):
                    return False, "Choose one of the next three days."
            # Friends may say no if the new day is too late.
            course = game["courses"][encounter["course"]]
            if choice == "negotiate":
                rejection = ""
                if course["assignment_status"] == "pending" and game["day"] <= course["due_day"] < day:
                    rejection = "That is after our assignment deadline."
                elif course["exam_status"] == "pending" and game["day"] <= course["exam_day"] < day:
                    rejection = "That is after our final exam."
                elif game["relationships"][friend] < 30 and day > game["day"] + 1:
                    rejection = "I'd rather not wait that long."
                if rejection:
                    reply = npc_reply(game, friend, f"Reject Day {day}. {rejection} Ask for another choice.",
                                      "Sorry, that day won't work for me.", reason)
                    encounter["dialogue"] = reply
                    encounter["decision"] = rejection + " No promise was made. Choose another day, accept today, or decline."
                    return True, encounter["decision"]
            if sum(p["day"] == day and p["status"] == "pending" for p in game["promises"]) >= 4:
                return False, "That day is already full. Choose another day."
            game["promises"].append({"id": uuid.uuid4().hex, "friend": friend,
                                     "course": encounter["course"], "day": day, "status": "pending"})
            reply = npc_reply(game, friend, f"Agree to study on Day {day}.",
                              f"Sounds good! See you on Day {day}.", reason)
            message = f"{friend}: {reply} Promise saved for Day {day}."
        else:
            return False, "Please accept, decline, or negotiate."
    game["encounter"] = None
    return True, message


# Studying with a friend takes the same time and energy as studying alone.
def attend_promise(game, promise_id):
    if game["finished"] or game["recap_pending"] or game["encounter"]:
        return False, "Please respond to the popup first."
    for promise in game["promises"]:
        if promise["id"] == promise_id and promise["status"] == "pending" and promise["day"] == game["day"]:
            before = stat_snapshot(game)
            hours = game["hours"]
            message = perform_activity(game, "study", promise["course"])
            if hours == game["hours"]:
                return False, message
            course = game["courses"][promise["course"]]
            course["progress"] = min(100, course["progress"] + 5)
            assignment_message = game["last_action"].get("assignment", "") or complete_assignment(game, course)
            game["happiness"] += 10
            check_stats(game)
            relationship_change(game, promise["friend"], 15)
            promise["status"] = "kept"
            game["last_action"] = {"name": "Study with " + promise["friend"], "changes": stat_changes(game, before), "assignment": assignment_message}
            reply = npc_reply(game, promise["friend"], "The player kept the study promise. Thank them.",
                              "Thanks for showing up! That was really helpful.")
            return True, f"Promise kept! {promise['friend']}: {reply} Friendship +15, bonus course progress +5. " + assignment_message
    return False, "This study session is not available today."

# AI assistance: ChatGPT helped implement the pending-to-broken transition and friendship penalties.
# Check for missed study sessions.
def check_promises(game):
    messages = []
    for promise in game["promises"]:
        if promise["status"] == "pending" and promise["day"] <= game["day"]:
            promise["status"] = "broken"
            relationship_change(game, promise["friend"], -20)
            game["happiness"] -= 10
            reply = npc_reply(game, promise["friend"], "The player missed the promised study session. Express disappointment.",
                              "I waited for you. I hope we can study together next time.")
            messages.append(f"You missed your study session. {promise['friend']}: {reply} Friendship -20, happiness -10.")
    return messages


def friend_bonus(game):
    # Each friend gets a chance to help, but only one can help per day.
    friends = list(FRIENDS)
    random.shuffle(friends)
    for friend in friends:
        score = game["relationships"][friend]
        if score >= 80:
            chance = 0.40
        elif score >= 60:
            chance = 0.20
        else:
            continue
        if random.random() >= chance:
            continue

        course = game["courses"][FRIENDS[friend]]
        before = stat_snapshot(game)
        old_progress = course["progress"]
        course["progress"] = min(100, old_progress + 10)
        progress = course["progress"] - old_progress
        if friend == "Sophia":
            game["gpa"] += 0.05
            fallback = "I made some review notes for you. Hope they help!"
        elif friend == "Alex":
            game["energy"] += 10
            fallback = "I figured out that coding problem. Let me help you out!"
        else:
            game["happiness"] += 15
            fallback = "You look stressed. I brought you some boba and review notes!"
        check_stats(game)
        assignment = complete_assignment(game, course)
        reply = npc_reply(game, friend, f"Help the player with {course['name']}. " + fallback, fallback)
        message = f"{reply} {course['name']} progress +{progress}%."
        if assignment:
            message += " " + assignment
        changes = stat_changes(game, before)
        return {"name": friend + " helped you", "message": message,
                "changes": {stat: value for stat, value in changes.items() if value != 0},
                "tone": "positive"}
    return None

# ----------------------------------------------------------------------
# Cat care
# ----------------------------------------------------------------------

# Pay for cat care and increase happiness each day.
def care_for_cat(game):
    if not game["cat"]:
        return ""
    cost = min(CAT_COST, game["money"])
    game["money"] -= cost
    game["happiness"] += CAT_HAPPINESS
    game["cat_days"] += 1
    if cost < CAT_COST:
        return f"{game['cat_name']} kept you company! You paid ${cost} of the $10 care cost; happiness +12 before limits."
    return f"{game['cat_name']} kept you company! Cat care -$10, happiness +12 before limits."
# ----------------------------------------------------------------------
# Daily settlement and progress records
# ----------------------------------------------------------------------

# Finish the current day.
def next_day(game):
    if game["finished"]:
        return "The game has ended."

    if game["recap_pending"] or game["encounter"]:
        return "Please respond to the popup first."
    messages = []
    # Pay wages before taking out daily expenses.
    wages_paid = pay_wages(game)
    if wages_paid:
        messages.append(f"Payday! ${wages_paid} transferred to your cash.")
    # Daily academic pressure.
    game["gpa"] -= 0.05
    messages.append("Daily academic pressure: GPA -0.05.")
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
    messages.append("Daily stress: happiness -10.")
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
    messages.extend(check_promises(game))
    check_stats(game)
    help_event = friend_bonus(game)
    messages.extend(check_deadlines(game))
    check_stats(game)
    cat_message = care_for_cat(game)
    if cat_message:
        messages.append(cat_message)
    check_stats(game)
    # Pick the random events for today.
    random_event(game)
    if help_event:
        game["events"].append(help_event)
    # Overnight recovery
    game["energy"] += 10
    check_stats(game)
    messages.append("Overnight recovery: energy +10 before limits.")
    # Save the daily report and stat changes.
    game["last_summary"] = messages
    game["daily_change"] = stat_changes(game, game["day_start"])
    game["recap_pending"] = True
    game["last_action"] = None
    # Save the daily stats for the results and charts.
    game["daily_records"].append({
        "day": game["day"], "gpa": game["gpa"], "money": game["money"],
        "energy": game["energy"], "happiness": game["happiness"],
        "study_hours": game["study_hours"], "events": game["events"].copy(),
        "unpaid_wages": game["unpaid_wages"], "wages_paid": wages_paid,
        "accounting": game["courses"]["accounting"]["progress"],
        "itm": game["courses"]["itm"]["progress"],
        "statistics": game["courses"]["statistics"]["progress"],
        "cat": game["cat"], "cat_name": game["cat_name"], "promises_kept": sum(p["status"] == "kept" for p in game["promises"]),
        "promises_broken": sum(p["status"] == "broken" for p in game["promises"]),
        "friendship": round(sum(game["relationships"].values()) / len(FRIENDS), 1),
        "changes": game["daily_change"].copy(),
    })
    # Finish the game
    if game["day"] >= TOTAL_DAYS:
        game["finished"] = True

        return "Your 14-day journey is complete. Your results have been saved."
    # Reset hours for the next day.
    game["day"] += 1
    game["hours"] = DAILY_HOURS
    game["study_hours"] = 0
    game["day_start"] = stat_snapshot(game)
    make_encounter(game)
    return f"Day {game['day'] - 1} complete. You are ready for Day {game['day']}."

# Check if the saved game has valid data.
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
        if not isinstance(game["recap_pending"], bool) or not isinstance(game["cat"], bool) or not isinstance(game["cat_offered"], bool):
            raise ValueError("Invalid popup or cat status")
        if game["recap_pending"] and not game["daily_records"]:
            raise ValueError("Missing daily report")
        if not isinstance(game["cat_name"], str) or len(game["cat_name"]) > 20 or (game["cat"] and (not game["cat_name"].strip() or not game["cat_name"].isprintable())):
            raise ValueError("Invalid cat name")
        if type(game["cat_days"]) is not int or not 0 <= game["cat_days"] <= TOTAL_DAYS:
            raise ValueError("Invalid cat care days")
        for stat in STAT_NAMES:
            if type(game["day_start"][stat]) not in (int, float):
                raise ValueError("Invalid daily starting stats")
        encounter = game["encounter"]
        if encounter is not None:
            if encounter["type"] not in ["cat", "invite"]:
                raise ValueError("Invalid encounter")
            if encounter["type"] == "invite" and FRIENDS[encounter["friend"]] != encounter["course"]:
                raise ValueError("Invalid study invitation")
        for friend in FRIENDS:
            history = game["npc_history"][friend]
            if not isinstance(history, list) or len(history) > 3:
                raise ValueError("Invalid NPC history")
            for item in history:
                if not isinstance(item["outcome"], str) or not isinstance(item["reply"], str):
                    raise ValueError("Invalid NPC message")
        if not isinstance(game["promises"], list):
            raise ValueError("Invalid promises")
        if set(game["relationships"]) != set(FRIENDS):
            raise ValueError("Invalid friends")
        for score in game["relationships"].values():
            if type(score) is not int or not 0 <= score <= 100:
                raise ValueError("Invalid friendship score")
        for promise in game["promises"]:
            if promise["friend"] not in FRIENDS or promise["course"] not in COURSE_PROFILES or promise["status"] not in ["pending", "kept", "broken"] or not 1 <= promise["day"] <= TOTAL_DAYS:
                raise ValueError("Invalid promise")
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



# ----------------------------------------------------------------------
# Endings and achievements
# ----------------------------------------------------------------------

# Choose the ending based on the final stats.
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



# Add extra endings without replacing the main ending.
def get_bonus_endings(game):
    endings = []
    if game["cat"] and game["cat_days"] > 0:
        endings.append(("The Cat Parent", f"You survived finals with {game['cat_name']} by your side."))
    if min(game["relationships"].values()) >= 65:
        endings.append(("The Social Support Star", "You built a strong support system."))
    if sum(p["status"] == "broken" for p in game["promises"]) >= 2:
        endings.append(("The Flaky Student", "Not all of your promises survived finals."))
    return endings


# Check which achievements the player earned.
def get_achievements(game):
    achievements = []
    records = game["daily_records"]
    if all(c["assignment_status"] == "completed" for c in game["courses"].values()):
        achievements.append(("Deadline Hero", "Completed every assignment."))
    if len(records) == TOTAL_DAYS and all(d.get("study_hours", 0) > 0 for d in records):
        achievements.append(("Study Streak", "Studied on all 14 days."))
    if game["money"] >= 300:
        achievements.append(("Money Saver", "Finished with at least $300."))
    if game["cat"] and game["cat_days"] >= 7:
        achievements.append(("Cat Lover", "Cared for your cat for at least 7 days."))
    if sum(p["status"] == "kept" for p in game["promises"]) >= 3 and not any(p["status"] == "broken" for p in game["promises"]):
        achievements.append(("Promise Keeper", "Kept at least three promises and broke none."))
    if all(c["exam_status"] == "ready" for c in game["courses"].values()):
        achievements.append(("Finals Ready", "Prepared for all three finals."))
    return achievements
