# Final Week Survival – Final Technical Requirements

ITM 352 – Assignment 4  
Ziyan He and Ziling He

# 1. Requirements from Our Original Proposal

### 1. Time and resource management

The player must manage limited time and resources over 14 days. Each day starts with eight available hours, and each activity takes two hours. The player can study, work, rest, or socialize. The game updates GPA, cash, energy, and happiness based on the player's choices. We use happiness to represent well-being and the effects of stress instead of a separate stress score. The program checks whether the player has enough time, energy, and money before allowing an action.

Implementation: `new_game()`, `perform_activity()`, `check_stats()` and `next_day()` in `game.py`.

Status: Implemented. Tests T01–T04, T08, T09, T12 and T14 passed.

### 2. Academic progress and deadlines

The game must include Accounting, ITM, and Statistics. Each course has an assignment deadline, a progress target, and a final exam. Studying increases course progress and GPA. Completing an assignment on time gives a GPA bonus, while missing a deadline or being unprepared for a final reduces GPA.

Implementation: Course settings in `courses.json` and the `complete_assignment()` and `check_deadlines()` functions in `game.py`.

Status: Implemented. Tests T02, T06, T07 and N07 passed.

### 3. Wages, paydays, and living expenses

The player must balance part-time work and daily expenses. Working adds unpaid wages instead of immediately adding cash. Wages are paid at the end of Days 4, 7, 11, and 14. Living expenses are deducted each day, and not having enough money reduces happiness.

Implementation: `perform_activity()`, `pay_wages()` and `next_day()` in `game.py`.

Status: Implemented. Tests T03, T05 and T14 passed. Daily expense handling is also present in the game logic.

 ### 4. Random events

The game must include unexpected events that affect the player's decisions and results. Events include missing the bus, getting sick, receiving a scholarship, and having group project problems. The Lucky Student has a higher chance of receiving a good event. Each day's events and actual stat changes are recorded and displayed in the daily report.

Implementation: `RANDOM_EVENTS`, `random_event()`, `apply_event()` and `next_day()` in `game.py`.

Status: Implemented. Tests T09, T12 and T14 passed. The browser display and screen effects are covered by manual test M04.

### 5. Promise and friendship system

Players can accept, decline, or suggest a different date. The program checks the proposed date, course deadlines, friendship level, and existing promises. Attending a meeting takes two hours and provides study and friendship benefits. Declining or missing a meeting reduces friendship. Completed and broken promises remain recorded. Strong friendships can also lead to future help with studying and well-being.

Implementation: `make_encounter()`, `respond_encounter()`, `attend_promise()`, `check_promises()` and `friend_bonus()` in `game.py`.

Status: Implemented with a revised scope. Tests T11 and N01–N09 passed for the implemented features.

### 6. Web application and user interaction

The application must use Python and Flask so that players can interact with the game in a browser. HTML forms and buttons collect player choices, and Flask routes process the input and display updated game information. Lists and dictionaries store activities, events, courses, promises, and player information. Separate functions handle different parts of the game.

Implementation: `app.py`, `game.py`, HTML templates, and `static/css/style.css`.

Status: Implemented. All 14 reviewed Jinja templates compiled, and 22 simulated page-rendering checks passed. Full browser interaction and final styling require local verification.

### 7. Save and load game data

The game must save player progress so that players can return later. JSON stores character and course settings, account information, and game progress, including promise states and friendship scores. Random event definitions are stored as Python dictionaries and lists, while the events that occur during play are saved in JSON game records.

Implementation: `storage.py`, `upgrade_game()`, `add_new_fields()` and `validate_game()` in `game.py`.

Status: Implemented. Tests T08, T13, T14 and N09 passed for game data, including JSON serialization and old-save migration. Actual account login, file persistence, and restart recovery are covered by manual tests M07–M08.

### 8. Final results and CSV export

The game must show the player's final performance, including GPA, money, energy, happiness, and kept or broken promises. It also displays course results, daily records, endings, and achievements. Players can download their daily records as a CSV file for further analysis. The CSV contains daily summaries, not a complete log of every individual button click.

Implementation: `get_ending()`, `get_bonus_endings()`, `get_achievements()` in `game.py`, the `results()` and `export_csv()` routes in `app.py`, and `results.html`.

Status: Implemented. T14 passed for full-game records and ending generation. The results template and CSV links rendered successfully. Actual download and completed-game history are covered by M09 and M11.

### 9. Data analysis with Pandas

The program must analyze the player's saved game data. We use Pandas to turn the 14 daily records into a DataFrame. We calculate average GPA, highest GPA, total study hours, total wages received, average energy, and average happiness. This helps the player understand overall performance instead of only looking at the last day.

Implementation: `results()` in `app.py` uses `DataFrame()`, `mean()`, `sum()` and `max()`.

Status: Implemented. Test T15 passed; all six statistics matched regular Python calculations. The results template also rendered these values.

### 10. Statistical charts

The game must visualize how the player's performance changes over time. Matplotlib creates four line charts for GPA, cash, energy, and happiness, starting with the initial values and continuing through Day 14. A backup SVG chart is available if Matplotlib cannot generate the image.

Implementation: `charts.py` and `results.html`.

Status: Implemented. Test T16 passed for PNG chart generation and embedded image data. Final browser display is covered by M09.

### 11. Error handling and testing

The program must handle invalid choices and protect game data. It checks invalid activities, insufficient resources, incorrect dates, repeated actions, and invalid saved values. Account and file handling include input validation, password hashing, and error messages for unreadable data. Game IDs, revision numbers, and form tokens are used to protect form submissions.

Implementation: `app.py`, `game.py`, `storage.py`, `test.py` and `test_npc.py`.

Status: Implemented. Relevant automated tests include T04, T05, T09, T12, T13 and N02–N03. Full Flask request handling, missing or corrupted account/save files, and stale form submissions still require separate local verification. See `Testing_Results.md` for the full testing plan and results.

## 3. Features Added During Development

### Character selection and special abilities

We added six playable character profiles, each with different starting stats and abilities. Players can choose a character before starting a new game. T01 passed; actual character artwork is covered by M02.

### Account system

We added registration, login, logout, separate player saves, and completed-game history. Passwords are stored as hashes rather than plain text. These features are present in `app.py` and `storage.py`; manual account and persistence tests are listed as M01 and M07–M08.

### Cat adoption

Players may adopt a cat during the game, give it a name, and receive happiness benefits in exchange for daily care costs. The cat can trigger its own random events. T10 and T14 passed; the cat image and browser interaction are covered by M06.

### AI NPC dialogue and friendship rewards

We extended the Promise System using the OpenRouter API from our final class exercise. The three NPCs have different personalities, and their replies can use the current game context, friendship score, course deadlines, and recent interactions. Players may also enter a reason for declining or rescheduling. Python decides the game outcome, while AI generates dialogue. Default replies keep the game playable without an API key or network connection.

Friends with scores of 60 or higher may provide course progress and stat bonuses. Friends with scores of 80 or higher have a greater chance of helping, and at most one friend helps per day. Tests N01–N10 passed, including simulated API success and failure. A real API request was not part of those automated tests; live API verification is covered by M10.

### User interface improvements

We added pixel-art characters, a campus scene, dynamic stat bars, daily report popups, and red or green effects for random events. We also added bonus endings and achievements. The templates passed compilation and simulated rendering checks; browser appearance and animation still require local verification.

## 4. Stretch Goal – Finite State Machines (FSM)

Our  stretch goal was to use finite state machines to manage promises and their transitions. In the final game, we use a simple finite-state approach with dictionaries and conditional statements.
Before an agreement is created, the player receives an invitation and can accept, decline, or negotiate. If the player accepts or both sides agree on a valid date, the program creates a promise with the status `pending`. If the proposed date is rejected, the invitation stays open and no promise is created.

Once a promise exists, it has three possible stored states:

- `pending`: The study session is scheduled but has not happened yet.
- `kept`: The player attends the study session on the agreed day. The program updates course progress and friendship.
- `broken`: The player misses the scheduled session. The program reduces friendship and happiness.

The allowed transitions are `pending` to `kept` and `pending` to `broken`. The program checks the current status before changing a promise, so completed or broken promises are not processed again. The promise status is also saved in JSON so that the game can retain its progress. Friendship scores influence later negotiation decisions and the chance of receiving help.

The state logic is implemented in `respond_encounter()`, `attend_promise()`, and `check_promises()`. Tests T11 and N01–N03 verify invitation and promise behavior, while T13–T14 and N09 cover saved-game compatibility and JSON data validation. Actual restoration of an active promise after restarting the server should be checked locally under M07. 


## 5. Testing and Documentation

The latest documented automated test run passed all 16 game tests and all 10 NPC tests. The reviewed templates also passed 14 compilation checks and 22 simulated page-rendering checks. These checks used ChatGPT assistance, the uploaded source files and earlier character/course configuration files. 

See `Test.md`for testing evidence, and `AI_Usage.md` for AI assistance. The final local browser tests and any changes made after the reviewed uploads should be recorded separately. This requirements document is based on the original Project Proposal and reviewed final code; the Project Checkpoint was not available when this document was revised.
