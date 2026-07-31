"""
Your weekly classes, grouped by subject. The bot sends one separate poll
per subject group (e.g. one for Math, one for Econs).

- id: short unique code, no spaces (used internally, never shown to you)
- subject: groups classes into separate polls (e.g. "Math", "Econs")
- name: display name shown in the poll and in answers
- day: one of Monday, Tuesday, Wednesday, Thursday, Friday, Saturday, Sunday
- time: display string for the time slot (not used in any calculation)
"""

CLASSES = [
    # --- Math ---
    {"id": "math_e1_tue", "subject": "Math", "name": "E1", "day": "Tuesday",   "time": "4-6pm"},
    {"id": "math_e1_wed", "subject": "Math", "name": "E1", "day": "Wednesday", "time": "6-8pm"},
    {"id": "math_h1_tue", "subject": "Math", "name": "H1", "day": "Tuesday",   "time": "6-8pm"},
    {"id": "math_h1_wed", "subject": "Math", "name": "H1", "day": "Wednesday", "time": "4-6pm"},
    {"id": "math_e2_sat", "subject": "Math", "name": "E2", "day": "Saturday",  "time": "10am-12pm"},
    {"id": "math_e2_sun", "subject": "Math", "name": "E2", "day": "Sunday",    "time": "3-5pm"},
    {"id": "math_h2_sat", "subject": "Math", "name": "H2", "day": "Saturday",  "time": "12:30-2:30pm"},
    {"id": "math_h2_sun", "subject": "Math", "name": "H2", "day": "Sunday",    "time": "12:30-2:30pm"},
    {"id": "math_tt_thu", "subject": "Math", "name": "TT", "day": "Thursday",  "time": "5-8pm"},
    {"id": "math_tt_fri", "subject": "Math", "name": "TT", "day": "Friday",    "time": "5-8pm"},

    # --- Econs ---
    {"id": "econs_l1_fri", "subject": "Econs", "name": "L1", "day": "Friday",   "time": "4:30-6:30pm"},
    {"id": "econs_l2_sat", "subject": "Econs", "name": "L2", "day": "Saturday", "time": "12:15-2:15pm"},
]

# IANA timezone name — controls what "this week" / "today" mean for the bot
TIMEZONE = "Asia/Singapore"
