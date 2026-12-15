Use of AI – Final Week Survival
Ziyan He and Ziling He
ITM 352 – Assignment 4
1. How We Used AI
We developed Final Week Survival by applying what we learned in ITM 352. We used functions, lists, dictionaries, loops, if statements, JSON, Flask, Pandas, and Matplotlib to build the game. ChatGPT helped draft and revise parts of the code and gave us extra help with features that were harder to implement. We made decisions about the game rules, features, and interface, and made changes as the project developed.

2. Specific Areas Where We Used AI
# Game Logic (game.py)
We applied basic Python concepts to manage activities, player stats, random events, wages, and course progress. ChatGPT helped us improve more complex features, especially state transitions in the Promise System.
# Flask and HTML (app.py and templates/)
We applied what we learned about Flask routes, HTML forms, and sessions to build the web application. ChatGPT helped us prevent duplicate submissions, implement popups, and connect the NPC features. We adjusted the interface based on our gameplay experience.
# Saving and Loading Data (storage.py)
We used JSON and file I/O to store account information and game progress. We asked ChatGPT for help with more advanced parts, such as using temporary files and file locks to reduce the chance of damaging a save. 
# Data Analysis and Charts (app.py, charts.py, and results.html)
We applied the Pandas methods we learned in class, including DataFrame(), mean(), sum(), and max(), to summarize the daily records.  We also used Matplotlib to show changes in GPA, cash, energy, and happiness. When the charts did not display correctly, ChatGPT helped us embed the chart in the webpage and add a backup chart. We later asked to simplify the plotting code to the plt.plot() style we were more familiar with.
# AI NPC System (npc.py, game.py, app.py, and _popup.html)
We used our class exercise as a starting point for the OpenRouter API. ChatGPT helped us improve NPC personalities, conversation memory, and API error handling. Python handles the friendship scores, study schedules, and rewards, while AI only generates dialogue.
# Interface and Game Content
ChatGPT helped with the HTML and CSS layout, progress bars, screen effects， We also used AI to generate character images, icons, and background images so the game would have a more unified visual style.
# Debugging, Testing, and Documentation
We asked ChatGPT to help identify problems such as chart display errors, and an incorrectly closed HTML form. We also used AI to help prepare test.py and test_npc.py, run automated tests, simplify code comments, and organize the README, technical requirements, and testing documentation.

3. Examples of Our Prompts and Changes
- Promise System: We asked how to apply finite state machines to manage pending, kept, and broken promises. ChatGPT helped us improve state transitions and prevent invalid or repeated actions.
- NPC Conversation Memory: We asked how to maintain conversation history for each NPC while keeping API requests short and preventing AI from changing the game rules.
- We asked AI to help debug the missing function and HTML form problems. We used the error messages to locate the relevant sections and corrected them.


4. Checking the Results
We reviewed and tested AI suggestions before using them in our final project. All 26 automated tests passed, including 30 complete game simulations. We checked game logic, calculations, saved data, and NPC interactions. We also tested simulated API responses and failures to make sure the game could continue without an AI connection. Live API and browser testing are separate manual checks.