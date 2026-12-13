# Final Week Survival — Version 3

## How to install

1. Back up your current project, including `data/users.json` and `saves/`.
2. Extract the ZIP and copy its files into your existing project, preserving the folder structure. Merge folders; do not replace entire folders in Finder. In particular, keep your existing `static/images/`, `static/icons/`, `data/users.json`, and `saves/`. This ZIP includes the new orange cat sprite but not the previous character, campus, or icon art, or personal account data.
3. Stop the running Flask server with Control+C. In the project folder run:

   ```bash
   python3 -m pip install -r requirements.txt
   python3 app.py
   ```

4. Open http://127.0.0.1:5001 and log in again. If Matplotlib installation fails, install just Flask (`python3 -m pip install Flask`) and run the app; the final page includes a pure-Python SVG chart fallback.
5. Start a new game to see all features. Compatible earlier saves are upgraded when opened; prior awards are not paid again. Old adopted cats default to Mochi, and old Mia relationships, pending invitations, and promises migrate to Sophia. Historical event messages are left as originally recorded.

## What is new

- Name your cat during adoption (1–20 printable characters; blank defaults to Mochi). Your name is saved in JSON and used in daily reports, the campus scene, the sidebar, final results, and new CSV records. The orange cat sprite is included at `static/images/cat/orange_cat.png`.
- Cat care still costs $10/day (up to available cash) and gives +12 happiness before the cap. There is a 30% chance of an additional cat event each day after adoption: notes knocked over, a lap nap, vet checkup, or a viral photo.
- Sophia replaces Mia as the Accounting classmate. Existing friends/negotiation/promise rules and friendship bars remain. Final results now show the friendship bars too.
- GPA, cash, energy, and happiness have animated status bars. GPA uses 4.00, energy and happiness 100, and cash uses a $500 display scale; cash above $500 is still retained and displayed as a number. Bars and net changes are calculated from actual saved stats. Animation can replay on refresh, without changing game state.
- Daily report gets one gentle red pulse for bad/mixed events, green for positive-only events, and no color pulse for neutral events. Reduced-motion settings disable the animations. The existing event recap is still persisted, and reloading does not reroll events.
- Assignments now give up to +0.08 GPA immediately when their progress target is met on or before the deadline. The reward is applied once; GPA stays capped at 4.00. Missed assignments still cost 0.10, and prepared finals still give +0.10. The previous update gave +0.05 at the deadline.
- All-nighter is a fifth, two-hour activity: +0.12 GPA, normal study progress plus 10 percentage points, -35 energy, -15 happiness. It uses the selected course and counts as studying. It does not add extra hours to the day.
- Ten new general events were added to the original ten: Cancelled Class, Free Campus Lunch, Helpful Classmate, Unexpected Tip, Printer Disaster, Laptop Crash, Missed the Bus, Rainy Campus, Free Boba, and Group Project Trouble. The Lucky Student retains a 70% positive general-event probability versus 35% for others; cat and conditional events are separate.
- Final results use four line charts, embedded directly as image data in the HTML. Matplotlib uses a headless rendering backend, with a pure-Python SVG backup if the library raises an error. There is no chart folder to create. The previous chart failure's exact cause is unknown because no traceback was supplied.
- Three bonus endings (The Cat Parent, The Social Support Star, The Flaky Student) supplement rather than replace the primary ending. Six achievements: Deadline Hero, Study Streak, Money Saver, Cat Lover, Promise Keeper, Finals Ready. The criteria are in `get_bonus_endings()` and `get_achievements()`.
- No JavaScript. All state changes still use Flask forms, Python, JSON, and the existing save system. New rules and reward amounts are provisional balance choices.

## Quick local test

- Start a new game as Lucky Student. Check the bars after Study, Work, and All-nighter. Complete an assignment before its due date; verify the reward appears once.
- End days and check the report animation. Respond to Sophia or another friend's invitation, negotiate a different day, and keep or miss the meeting.
- Play through Days 3–8. When the cat appears, adopt and name it, check that the sprite/name appear in the campus scene, and verify nightly care costs and happiness. Try declining in a separate game.
- Finish Day 14, dismiss the last recap, and check the charts, bonus endings, achievements, and CSV download. Restart the server and check your saved game.

## Verification performed

All Python modules compiled. Fourteen Jinja templates compiled with the app's display-time filter supplied; strict Jinja rendering tested planner, popup and results branches with simulated template context. Sixty full 14-day simulations (six characters × ten seeds) passed, including JSON round trips, adoption/decline, promise acceptance/decline/negotiation, all four cat events, migration from the previous Mia-based save, assignment rewards (including at the GPA cap), all-nighter, and all paydays. A Matplotlib PNG and a four-series SVG fallback rendered from actual simulated records; the fallback was tested by forcing an ImportError. Flask and Werkzeug were not installed in the editing environment, and no browser executable was available, so real HTTP, login and visual browser tests have not been performed. Run the local test above before final submission.

## AI use — adapt for your documentation

ChatGPT helped revise game.py to add named pets, more random events, immediate assignment rewards, an all-nighter activity, bonus endings, and achievements; app.py to pass the new data and embed the results charts; charts.py to use Matplotlib with an SVG fallback; and the Jinja templates and CSS to add animated stat bars, gentle event colors, and pet/achievement displays. Image generation was used to create the orange tabby sprite. ChatGPT also helped run Python game simulations, save compatibility checks, and Jinja rendering tests. Review the new rules and code and report your own local testing before submitting.
