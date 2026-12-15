# Final Week Survival
# ITM 352 – Assignment 4 | Fall 2026 | Section 002
# Team: Ziyan He and Ziling He

- Project overview
Final Week Survival is a Python web game that simulates the last 14 days of a college semester. The player has limited time and must balance school, work, money, energy, happiness, and friendships. We wanted to make a game that feels relatable to college students while applying the programming concepts from ITM 352. It is also a decision-making tool: the player can compare different choices and see how they affect academic performance and well-being over time.
How to run the game
1. Clone or download the repository and open the Assignment 4 folder in VS Code.
2. Install Python 3 (Python 3.10 or newer is recommended). In the terminal, run:
   python3 -m pip install -r requirements.txt
3. Start the web application:
   python3 app.py
4. Open http://127.0.0.1:5001 in a browser. Register an account or log in. The account file and player saves are created when needed.
Optional AI dialogue setup

# The game works without an API key. To enable AI-generated NPC dialogue, create a local .env file in the same folder as app.py:
OPENROUTER_API_KEY=your_own_key_here
NPC_AI_ENABLED=1
The game uses the openrouter/free model through the OpenAI Python client. If the key is missing, the API is unavailable, or AI is disabled, the NPC uses a regular fallback message. Set NPC_AI_ENABLED=0 to disable AI. Do not put private information in optional NPC messages because the message and relevant game context are sent to OpenRouter when AI is enabled. Never commit .env, real account files, or private saves to GitHub.

How to play
- Choose one of six characters. Each character has different starting stats and special abilities.
- Each day has 8 available hours. Study, Work, Rest, and Socialize each take 2 hours. Study improves GPA and course progress; Work earns unpaid wages; Rest restores energy; Socialize increases happiness but costs cash.
- Prepare for Accounting, ITM, and Statistics assignments due on Days 6, 9, and 12, with targets of 45%, 60%, and 75%. Finals are on Day 14 and require 75% progress in each course. Completing an assignment on time earns a one-time GPA bonus of up to 0.08.
- Wages are paid on Days 4, 7, 11, and 14. Daily expenses, stress, academic pressure, and random events affect the player's stats.
- Accept, decline, or suggest a different day when Sophia, Alex, or Jamie invites you to study. Keep promises to improve friendships and receive additional course progress and happiness. Missing a promise lowers friendship and happiness.
- Friends with a score of 60–79 have a 20% chance to help when checked each day; friends with a score of 80–100 have a 40% chance. At most one friend helps per day. Their help can improve course progress, GPA, energy, or happiness.
- A cat adoption opportunity appears between Days 3 and 8. Name the cat and take care of it for up to $10 per day; it adds up to 12 happiness before stat limits and may trigger special events.
- End each day to see a report of changes and events. The game automatically saves progress. After Day 14, review the ending, course results, achievements, Pandas summary, charts, and daily records. Download the CSV file if you want to analyze the data further.

Main files
File or folder	Purpose
# app.py	
Flask routes, forms, sessions, game actions, results, Pandas, and CSV export
# game.py	
Game rules, characters, courses, random events, promises, cat care, rewards, and endings
# npc.py	
OpenRouter dialogue, NPC personalities, recent interactions, and fallback replies
# storage.py	
Account registration, password hashing, JSON save/load, and safe file writes
# charts.py	
Matplotlib charts and backup SVG charts
# static/characters.json	
Character profiles and activity overrides
# static/courses.json	
Course settings (the program also supports data/courses.json)
# static/css/, static/icons/, static/images/	
Page styles, icons, campus and character art, cat image
# templates/	
HTML/Jinja pages and reusable sections
data/users.json, saves/	Private runtime account and save data; not required in the repository
# test.py, 
test_npc.py	Automated game and NPC tests


Testing and documentation
Run the automated tests without live API calls:
NPC_AI_ENABLED=0 python3 -m unittest -v test test_npc
See [Technical_Requirements.md](Technical_Requirements.md),
[test.md](test.md), and [Use_Of_AI.md](Use_Of_AI.md)
for implementation details, testing results, and AI assistance.