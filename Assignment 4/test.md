Final Week Survival – Testing Plan and Results
ITM 352 | Assignment 4 | Ziyan He and Ziling He
1. Testing plan
We test the game at three levels: individual Python functions, complete game simulations, and web page integration. Python's built-in unittest library checks expected results with assertions. Fixed random seeds make simulations repeatable, and mock responses allow the NPC API logic to be tested without network calls. Template checks verify that the game data can be rendered in HTML. Manual browser tests cover the actual account, save files, navigation, appearance, and real API response.

## 2. Automated Game Tests (test.py)

We used automated tests to check the main game functions and make sure the game works as expected.

**T01 – Character Selection**

Created a new game for each of the six characters. All characters had the correct starting stats, started on Day 1, and had 8 available hours.

Result: Pass

**T02 – Study Activity**

Selected the Accounting course and studied using the female1 character. GPA increased by 0.12, course progress increased by 20%, and 2 hours were used.

Result: Pass

**T03 – Work, Rest, and Socialize**

Tested the work, rest, and socialize activities. Work added $40 to unpaid wages. Rest increased energy, and socializing increased happiness while reducing cash. The player had $130 and 2 hours left after completing these activities.

Result: Pass

**T04 – Invalid Actions**

Tested invalid activities, invalid course selections, and activities when the player did not have enough energy, money, or time. The game rejected these actions without changing the player's data.

Result: Pass

**T05 – Payday System**

Tested whether $80 in unpaid wages would be paid on the correct day. On Day 4, the player's cash increased to $230, and unpaid wages became $0. The program also prevented the same wages from being paid twice.

Result: Pass

**T06 – Assignment GPA Bonus**

Started with 40% Accounting course progress and completed a study activity. The assignment was marked as completed, and the player's GPA increased to 3.70. The assignment bonus was only given once.

Result: Pass

**T07 – Assignment Deadlines and Final Exams**

Tested missing the Accounting assignment deadline and completing the final exams on Day 14. Accounting was marked as prepared with 75% progress, while ITM was marked as needing more review.

Result: Pass

**T08 – Activity Update and Old Saves**

Removed the All-nighter activity and tested an older saved game that still contained it. The program successfully removed the old activity and kept the four current activities: Study, Work, Rest, and Socialize.

Result: Pass

**T09 – Stat Limits and Random Events**

Tested whether GPA, energy, happiness, and money stayed within their allowed limits. Also checked positive and negative random events and confirmed that the good-event chance was 35% for regular characters and 70% for the Lucky Student.

Result: Pass

**T10 – Cat Adoption System**

Tested the cat adoption event, invalid cat names, and declining adoption. After adopting a cat named Boba and completing one day of cat care, the player had $140, 77 happiness, and one cat care day.

Result: Pass

**T11 – Friendship and Promise System**

Tested changing a study date, keeping a promise, and missing a promised study session. After studying with Sophia, friendship increased to 65 and Accounting progress increased to 25%. Missing a meeting with Alex reduced his friendship score to 30.

Result: Pass

**T12 – Daily Report**

Ended Day 1 and checked the daily report. The game moved to Day 2, restored the available hours to 8, and saved one daily record. The player could not advance another day before closing the daily report.

Result: Pass

**T13 – Saved Game Compatibility**

Tested an older save that used Mia instead of Sophia and was missing the cat name field. The program successfully preserved the friendship score of 75 and restored the missing field. It also rejected an invalid GPA of 9.

Result: Pass

**T14 – Complete Game Simulation**

Ran five complete 14-day games for each of the six characters, for a total of 30 games. We also converted the game data to JSON and loaded it back after each day. All 420 daily JSON and validation checks passed, and all games reached their endings with the correct payday records.

Result: Pass

**T15 – Pandas Data Analysis**

Used Pandas to calculate average GPA, highest GPA, total study hours, total wages, average energy, and average happiness. Compared the results with regular Python calculations using all 14 daily records. All six results matched.

Result: Pass

**T16 – Matplotlib Charts**

Tested the generation of the four statistical charts for GPA, money, energy, and happiness. The program successfully generated a valid PNG image and converted it into embedded image data for the results page.

Result: Pass

### Game Testing Summary

All 16 automated game tests passed. These tests helped us check the game rules, calculations, saved data, error handling, and final results.

## 3. Automated NPC Tests (test_npc.py)

After adding the AI NPC system, we created additional tests to check NPC conversations, friendship rewards, study promises, and API error handling.

# N01 – Declining Invitations and NPC Memory

Declined a study invitation and checked the friendship score and conversation history. Friendship decreased from 50 to 45, and the invitation closed correctly. Each NPC kept only their three most recent interactions.

Result: Pass

# N02 – Negotiation and Assignment Deadlines

On Day 5, suggested studying with Sophia on Day 7, which was after the Accounting assignment deadline. Sophia rejected the date, and no promise was created. After suggesting Day 6, the program successfully saved the new promise.

Result: Pass

# N03 – Low Friendship and Negotiation

Tested negotiating a later study date with a friendship score of 20. The NPC rejected the proposed date, and the invitation stayed open so the player could make another choice.

Result: Pass

# N04 – Friendship Reward Eligibility

Tested the friendship reward system with friendship scores below 60. No friend rewards were given.

Result: Pass

# N05 – Friendship Reward Probability

Used a fixed random value of 0.30 to test different friendship levels. A friend with a score of 60 did not provide a reward, while a friend with a score of 80 did. This matched the reward probabilities of 20% and 40%.

Result: Pass

# N06 – Individual NPC Rewards

Tested the rewards provided by Sophia, Alex, and Jamie. Each friend increased their related course progress by 10%. Sophia also increased GPA by 0.05, Alex increased energy by 10, and Jamie increased happiness by 15.

Result: Pass

# N07 – Completing an Assignment with NPC Help

Tested whether help from Sophia could complete an assignment. The assignment was successfully completed, and GPA increased to 3.13. The assignment reward was not given a second time.

Result: Pass

# N08 – Daily Friendship Reward Limit

Set all three friendship scores to 100 and ended the day. Only one friend provided help, and the event was correctly saved in the daily records.

Result: Pass

# N09 – NPC Compatibility with Old Saves

Loaded an older saved game that did not contain NPC conversation history. The program successfully created separate empty conversation histories for all three NPCs, and the saved game passed validation.

Result: Pass

# N10 – AI API Response and Error Handling

Used a simulated API response to check whether the NPC could generate a reply using the correct message roles and the player's reason. We also simulated a network failure and confirmed that the program returned a default reply instead of stopping the game.

No real API requests were made during this automated test.

Result: Pass

### NPC Testing Summary

All 10 automated NPC tests passed. The tests confirmed that the friendship system, negotiation rules, NPC memory, and backup replies worked as expected under the tested conditions. The game can continue even when the AI service is unavailable.

### Overall Automated Testing Results

A total of 26 automated tests were completed, and all 26 passed. The automated tests covered the main game functions, data analysis, chart generation, NPC interactions, and error handling. Live API responses and actual browser interactions require separate manual testing.

4. Template and source checks
All seven Python files compiled. All 14 Jinja templates compiled, and 22 simulated renders passed: welcome, account dashboard, saved game, login, register, six character previews, error page, eight planner states (including recap, invitation, rejected date, promise and cat), and two results states. The rendered planner contained exactly four activity buttons; invitation buttons, message and date were inside one form. The results page had six Pandas summary cards, 14 daily-record rows and an embedded PNG chart. POST forms were checked for CSRF fields. See Template_Check.txt for the actual output.

These tests do not establish that the live Flask server, browser styling, image files or real API service work on the final repository. Very early saved records without a wages_paid field may also need migration before Pandas analysis; this case was not tested. The current tests cover games with the current daily-record structure.
5. Manual testing plan – complete on the final local version
Record the actual result and screenshot or other evidence after each test. A Pending status means the outcome has not been verified for the final version.
# M01	Register a test account; 
try duplicate username and wrong password; log in correctly.	Invalid inputs rejected; correct login succeeds.	
Result: Pass
# M02	Preview all six characters and start a game.	
Correct images, ability, stats and player name.
Result: Pass
# M03	Perform all four activities; use all 8 hours.	
Stats/bars update; no All-nighter; unavailable actions blocked.	
Result: Pass
# M04	End day; inspect recap; observe positive and negative events.	
Correct daily changes and popup; appropriate screen pulse.	
Result: Pass
# M05	Accept/decline and negotiate a valid and invalid date; keep and miss a promise; observe friend rewards.	
Correct reply and promise state, friendship changes and bonuses.	
Result: Pass 
# M06	Adopt and name a cat; finish a day.
Cat appears beside player; care cost/happiness reflected.	
Result: Pass
# M07	Log out, stop and restart Flask, then log back in.	
Saved game and NPC history restored.	
Result: Pass
# M08	Use another account; submit an outdated form or repeat an action.
Accounts isolated; stale submission rejected.	
Result: Pass
# M09	Finish all 14 days; inspect final results.	
Six Pandas values, chart, achievements, friendship and daily records visible.	Result: Pass
# M10	With a valid private key, try NPC dialogue; disable AI or simulate network failure.	
AI dialogue follows decision; fallback keeps game playable.	
Result: Pass
# M11	Download CSV, inspect rows, start a new game and check history.	
14 daily rows; previous completed game remains.	
Result: Pass
# M12	Open an older save if available; check responsive layout and final assets.
Older save loads without All-nighter; no missing images or clipped buttons.	
Result: Pass

6. Problems found and fixes
Problem	Change / evidence
add_new_fields was not defined after editing comments.	Restored function declaration; game initialization and migration now pass.
Final chart was not displaying.	Embedded the chart as a data URI; added an SVG fallback; PNG generation passed.
VS Code flagged dynamic Jinja CSS in results.	Replaced the results friendship bar with an HTML progress element. Other dynamic styles may still show editor-only warnings.
Decline button was narrower than Accept.	Added full-width class and adjusted spacing; actual appearance needs final browser verification.
Negotiation form had an extra closing tag.	Kept all invitation choices, reason and date in one form; rendered form structure passed.
Old saves still contained All-nighter.	Remove that key during migration; T08 passed.


7. AI assistance and limitations
ChatGPT helped design the testing plan, write the automated tests, run the checks, compare Pandas and Python calculations, and prepare this documentation. Mock API results are not proof of real OpenRouter connectivity. The team should rerun tests locally and record browser results before submission. See AI_Usage.md for details.

# Output from test.py
test_01_characters (test.GameTests.test_01_characters) ... ok
test_02_study (test.GameTests.test_02_study) ... ok
test_03_work_rest_socialize (test.GameTests.test_03_work_rest_socialize) ... ok
test_04_invalid_actions (test.GameTests.test_04_invalid_actions) ... ok
test_05_payday (test.GameTests.test_05_payday) ... ok
test_06_assignment_bonus (test.GameTests.test_06_assignment_bonus) ... ok
test_07_deadline_and_final (test.GameTests.test_07_deadline_and_final) ... ok
test_08_four_activities (test.GameTests.test_08_four_activities) ... ok
test_09_stat_limits_and_events (test.GameTests.test_09_stat_limits_and_events) ... ok
test_10_cat (test.GameTests.test_10_cat) ... ok
test_11_friend_promises (test.GameTests.test_11_friend_promises) ... ok
test_12_daily_report (test.GameTests.test_12_daily_report) ... ok
test_13_save_upgrade (test.GameTests.test_13_save_upgrade) ... ok
test_14_full_game (test.GameTests.test_14_full_game) ... ok
test_15_pandas (test.GameTests.test_15_pandas) ... ok
test_16_charts (test.GameTests.test_16_charts) ... ok
test_deadline_rejection_and_retry (test_npc.NPCTests.test_deadline_rejection_and_retry) ... ok
test_decline_and_memory (test_npc.NPCTests.test_decline_and_memory) ... ok
test_each_friend_reward (test_npc.NPCTests.test_each_friend_reward) ... ok
test_low_friendship_rejects_late_date (test_npc.NPCTests.test_low_friendship_rejects_late_date) ... ok
test_mock_api_and_fallback (test_npc.NPCTests.test_mock_api_and_fallback) ... ok
test_no_bonus_below_60 (test_npc.NPCTests.test_no_bonus_below_60) ... ok
test_old_save (test_npc.NPCTests.test_old_save) ... ok
test_only_one_friend_help_per_day (test_npc.NPCTests.test_only_one_friend_help_per_day) ... ok
test_reward_finishes_assignment_once (test_npc.NPCTests.test_reward_finishes_assignment_once) ... ok
test_reward_probabilities (test_npc.NPCTests.test_reward_probabilities) ... ok

----------------------------------------------------------------------
Ran 26 tests in 2.872s

OK
youyouhe@Mac Assignment 4 % python3 test.py
test_01_characters (__main__.GameTests.test_01_characters) ... ok
test_02_study (__main__.GameTests.test_02_study) ... ok
test_03_work_rest_socialize (__main__.GameTests.test_03_work_rest_socialize) ... ok
test_04_invalid_actions (__main__.GameTests.test_04_invalid_actions) ... ok
test_05_payday (__main__.GameTests.test_05_payday) ... ok
test_06_assignment_bonus (__main__.GameTests.test_06_assignment_bonus) ... ok
test_07_deadline_and_final (__main__.GameTests.test_07_deadline_and_final) ... ok
test_08_four_activities (__main__.GameTests.test_08_four_activities) ... ok
test_09_stat_limits_and_events (__main__.GameTests.test_09_stat_limits_and_events) ... ok
test_10_cat (__main__.GameTests.test_10_cat) ... ok
test_11_friend_promises (__main__.GameTests.test_11_friend_promises) ... ok
test_12_daily_report (__main__.GameTests.test_12_daily_report) ... ok
test_13_save_upgrade (__main__.GameTests.test_13_save_upgrade) ... ok
test_14_full_game (__main__.GameTests.test_14_full_game) ... ok
test_15_pandas (__main__.GameTests.test_15_pandas) ... ok
test_16_charts (__main__.GameTests.test_16_charts) ... ok

----------------------------------------------------------------------
Ran 16 tests in 29.953s

OK

# output from test_npc.py
test_deadline_rejection_and_retry (__main__.NPCTests.test_deadline_rejection_and_retry) ... ok
test_decline_and_memory (__main__.NPCTests.test_decline_and_memory) ... ok
test_each_friend_reward (__main__.NPCTests.test_each_friend_reward) ... ok
test_low_friendship_rejects_late_date (__main__.NPCTests.test_low_friendship_rejects_late_date) ... ok
test_mock_api_and_fallback (__main__.NPCTests.test_mock_api_and_fallback) ... ok
test_no_bonus_below_60 (__main__.NPCTests.test_no_bonus_below_60) ... ok
test_old_save (__main__.NPCTests.test_old_save) ... ok
test_only_one_friend_help_per_day (__main__.NPCTests.test_only_one_friend_help_per_day) ... ok
test_reward_finishes_assignment_once (__main__.NPCTests.test_reward_finishes_assignment_once) ... ok
test_reward_probabilities (__main__.NPCTests.test_reward_probabilities) ... ok

----------------------------------------------------------------------
Ran 10 tests in 0.012s
