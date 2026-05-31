"""
Quiz Game — Python CLI
-----------------------
Author  : Ashish Kumar Singh
Tech    : Python 3 (standard library only — no pip needed)
GitHub  : https://github.com/Ashish870code

Features:
  - 4 categories: General Knowledge, Technology, Science, Sports
  - 3 difficulty levels: Easy / Medium / Hard
  - Per-question countdown timer
  - Score multiplier based on difficulty
  - Leaderboard saved to leaderboard.json
  - Colorful terminal UI (ANSI colors)
"""

import json
import os
import random
import sys
import time
import threading

# ── ANSI Colours ───────────────────────────────────────────────────────────────
class C:
    RESET  = "\033[0m"
    BOLD   = "\033[1m"
    DIM    = "\033[2m"
    RED    = "\033[91m"
    GREEN  = "\033[92m"
    YELLOW = "\033[93m"
    BLUE   = "\033[94m"
    PURPLE = "\033[95m"
    CYAN   = "\033[96m"
    WHITE  = "\033[97m"
    BG_DARK= "\033[40m"

def clr(text, *codes):
    return "".join(codes) + str(text) + C.RESET

# ── Question Bank ──────────────────────────────────────────────────────────────
QUESTIONS = {
    "General Knowledge": [
        {"q": "What is the capital of France?",
         "options": ["A) Berlin", "B) Madrid", "C) Paris", "D) Rome"],
         "answer": "C", "difficulty": "easy"},
        {"q": "Which planet is known as the Red Planet?",
         "options": ["A) Venus", "B) Mars", "C) Jupiter", "D) Saturn"],
         "answer": "B", "difficulty": "easy"},
        {"q": "Who painted the Mona Lisa?",
         "options": ["A) Van Gogh", "B) Picasso", "C) Michelangelo", "D) Leonardo da Vinci"],
         "answer": "D", "difficulty": "easy"},
        {"q": "Which country has the largest population?",
         "options": ["A) USA", "B) India", "C) China", "D) Russia"],
         "answer": "B", "difficulty": "medium"},
        {"q": "What is the longest river in the world?",
         "options": ["A) Amazon", "B) Yangtze", "C) Nile", "D) Mississippi"],
         "answer": "C", "difficulty": "medium"},
        {"q": "In what year did World War II end?",
         "options": ["A) 1943", "B) 1944", "C) 1945", "D) 1946"],
         "answer": "C", "difficulty": "hard"},
    ],
    "Technology": [
        {"q": "What does 'HTML' stand for?",
         "options": ["A) HyperText Markup Language", "B) High Tech Modern Language",
                     "C) HyperText Machine Language", "D) None of these"],
         "answer": "A", "difficulty": "easy"},
        {"q": "Which language is known as the 'language of the web'?",
         "options": ["A) Python", "B) Java", "C) JavaScript", "D) C++"],
         "answer": "C", "difficulty": "easy"},
        {"q": "What does 'API' stand for?",
         "options": ["A) Applied Program Interface", "B) Application Programming Interface",
                     "C) Automated Program Interaction", "D) App Protocol Interface"],
         "answer": "B", "difficulty": "easy"},
        {"q": "Which company created the React.js framework?",
         "options": ["A) Google", "B) Microsoft", "C) Apple", "D) Meta (Facebook)"],
         "answer": "D", "difficulty": "medium"},
        {"q": "What does 'OOP' stand for in programming?",
         "options": ["A) Object Oriented Protocol", "B) Open Oriented Programming",
                     "C) Object Oriented Programming", "D) Optimized Object Processing"],
         "answer": "C", "difficulty": "medium"},
        {"q": "Which data structure uses LIFO (Last In First Out) order?",
         "options": ["A) Queue", "B) Stack", "C) Tree", "D) Graph"],
         "answer": "B", "difficulty": "hard"},
        {"q": "What is the time complexity of binary search?",
         "options": ["A) O(n)", "B) O(n^2)", "C) O(log n)", "D) O(1)"],
         "answer": "C", "difficulty": "hard"},
    ],
    "Science": [
        {"q": "What is the chemical symbol for water?",
         "options": ["A) WA", "B) H2O", "C) HO2", "D) OW"],
         "answer": "B", "difficulty": "easy"},
        {"q": "How many bones are in the adult human body?",
         "options": ["A) 196", "B) 200", "C) 206", "D) 212"],
         "answer": "C", "difficulty": "medium"},
        {"q": "What is the speed of light (approx)?",
         "options": ["A) 300,000 km/s", "B) 150,000 km/s", "C) 450,000 km/s", "D) 100,000 km/s"],
         "answer": "A", "difficulty": "medium"},
        {"q": "What is the most abundant gas in Earth's atmosphere?",
         "options": ["A) Oxygen", "B) Carbon Dioxide", "C) Nitrogen", "D) Hydrogen"],
         "answer": "C", "difficulty": "easy"},
        {"q": "What particle has a negative charge in an atom?",
         "options": ["A) Proton", "B) Neutron", "C) Electron", "D) Photon"],
         "answer": "C", "difficulty": "easy"},
        {"q": "What is the powerhouse of the cell?",
         "options": ["A) Nucleus", "B) Ribosome", "C) Mitochondria", "D) Golgi Apparatus"],
         "answer": "C", "difficulty": "hard"},
    ],
    "Sports": [
        {"q": "How many players are on a cricket team?",
         "options": ["A) 9", "B) 10", "C) 11", "D) 12"],
         "answer": "C", "difficulty": "easy"},
        {"q": "In which sport is the term 'hat-trick' used originally?",
         "options": ["A) Football", "B) Cricket", "C) Hockey", "D) Tennis"],
         "answer": "B", "difficulty": "medium"},
        {"q": "Which country has won the most FIFA World Cups?",
         "options": ["A) Germany", "B) Argentina", "C) Brazil", "D) Italy"],
         "answer": "C", "difficulty": "medium"},
        {"q": "How many points is a touchdown worth in American Football?",
         "options": ["A) 4", "B) 5", "C) 6", "D) 7"],
         "answer": "C", "difficulty": "hard"},
    ],
}

DIFFICULTY_MULTIPLIER = {"easy": 1, "medium": 2, "hard": 3}
DIFFICULTY_TIME       = {"easy": 20, "medium": 15, "hard": 10}
LEADERBOARD_FILE      = "leaderboard.json"


# ── Helpers ────────────────────────────────────────────────────────────────────
def clear():
    os.system("cls" if os.name == "nt" else "clear")

def banner():
    print(clr("=" * 56, C.BLUE, C.BOLD))
    print(clr("         🐍  PYTHON QUIZ GAME  🐍", C.CYAN, C.BOLD))
    print(clr("      Built by Ashish Kumar Singh", C.DIM))
    print(clr("=" * 56, C.BLUE, C.BOLD))

def divider():
    print(clr("─" * 56, C.DIM))

def load_leaderboard():
    if os.path.exists(LEADERBOARD_FILE):
        try:
            with open(LEADERBOARD_FILE) as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_leaderboard(board):
    with open(LEADERBOARD_FILE, "w") as f:
        json.dump(board, f, indent=2)

def show_leaderboard():
    board = load_leaderboard()
    clear(); banner()
    print(clr("\n🏆  TOP SCORES\n", C.YELLOW, C.BOLD))
    if not board:
        print(clr("  No scores yet! Be the first to play.", C.DIM))
    else:
        board.sort(key=lambda x: x["score"], reverse=True)
        for i, entry in enumerate(board[:10], 1):
            medal = ["🥇","🥈","🥉"][i-1] if i <= 3 else f" {i}."
            line = f"  {medal}  {entry['name']:<20} {entry['score']:>5} pts  |  {entry['category']}  |  {entry['difficulty']}"
            color = [C.YELLOW, C.WHITE, C.YELLOW][min(i-1,2)] if i <= 3 else C.DIM
            print(clr(line, color))
    print()
    input(clr("  Press Enter to continue...", C.DIM))

def get_input(prompt, valid=None, lower=True):
    while True:
        val = input(prompt).strip()
        if lower:
            val = val.lower()
        if valid is None or val in valid:
            return val
        print(clr(f"  ⚠  Please enter one of: {', '.join(valid)}", C.RED))


# ── Timed input ────────────────────────────────────────────────────────────────
def timed_input(prompt, timeout):
    """Returns (answer_str, time_taken). Returns ('', timeout) on timeout."""
    result   = [None]
    answered = [False]

    def _read():
        try:
            result[0] = input(prompt).strip().upper()
            answered[0] = True
        except Exception:
            pass

    t = threading.Thread(target=_read, daemon=True)
    t.start()

    start = time.time()
    while time.time() - start < timeout:
        if answered[0]:
            return result[0], round(time.time() - start, 1)
        time.sleep(0.1)

    # Timeout — print newline so display doesn't break
    print()
    return "", timeout


# ── Main Quiz Logic ────────────────────────────────────────────────────────────
def run_quiz(player_name, category, difficulty):
    all_qs = [q for q in QUESTIONS[category] if q["difficulty"] == difficulty]
    if not all_qs:
        all_qs = QUESTIONS[category]
    random.shuffle(all_qs)
    questions  = all_qs[:7]
    score      = 0
    correct    = 0
    multiplier = DIFFICULTY_MULTIPLIER[difficulty]
    timer_sec  = DIFFICULTY_TIME[difficulty]
    base_pts   = 10

    for idx, q in enumerate(questions, 1):
        clear(); banner()
        print(clr(f"\n  Player: {player_name}   |   Category: {category}   |   Difficulty: {difficulty.upper()}", C.DIM))
        print(clr(f"  Score: {score} pts", C.CYAN))
        divider()
        print(clr(f"\n  Q{idx}/{len(questions)}: {q['q']}\n", C.WHITE, C.BOLD))
        for opt in q["options"]:
            print(clr(f"    {opt}", C.WHITE))
        print()
        print(clr(f"  ⏱  Time limit: {timer_sec} seconds", C.YELLOW))
        print()

        answer, elapsed = timed_input(clr("  Your answer (A/B/C/D): ", C.CYAN), timer_sec)

        if answer == "":
            print(clr("\n  ⏰  Time's up!", C.RED, C.BOLD))
            time.sleep(1.2)
            continue

        if answer == q["answer"]:
            # Bonus for speed
            time_bonus = max(0, int((timer_sec - elapsed) / timer_sec * 5))
            pts = (base_pts + time_bonus) * multiplier
            score   += pts
            correct += 1
            print(clr(f"\n  ✅  Correct! +{pts} pts  (time bonus: +{time_bonus})", C.GREEN, C.BOLD))
        else:
            print(clr(f"\n  ❌  Wrong! Correct answer: {q['answer']}", C.RED, C.BOLD))

        time.sleep(1.4)

    return score, correct, len(questions)


def result_screen(player_name, score, correct, total, category, difficulty):
    clear(); banner()
    pct = int(correct / total * 100)
    grade = "🏆 Excellent!" if pct >= 90 else "⭐ Great!" if pct >= 70 else "👍 Good!" if pct >= 50 else "📚 Keep Practicing!"

    print(clr(f"\n  {'QUIZ COMPLETE!':^52}", C.CYAN, C.BOLD))
    divider()
    print(clr(f"\n  Player     : {player_name}", C.WHITE))
    print(clr(f"  Category   : {category}", C.WHITE))
    print(clr(f"  Difficulty : {difficulty.upper()}", C.WHITE))
    divider()
    print(clr(f"\n  Correct    : {correct} / {total}", C.GREEN))
    print(clr(f"  Accuracy   : {pct}%", C.YELLOW))
    print(clr(f"  Final Score: {score} pts", C.CYAN, C.BOLD))
    print(clr(f"\n  {grade}", C.YELLOW, C.BOLD))
    divider()

    # Save to leaderboard
    board = load_leaderboard()
    board.append({
        "name":       player_name,
        "score":      score,
        "correct":    correct,
        "total":      total,
        "category":   category,
        "difficulty": difficulty,
    })
    save_leaderboard(board)
    print(clr("\n  ✅  Score saved to leaderboard!\n", C.DIM))


def main():
    clear(); banner()
    print()

    # Player name
    player_name = input(clr("  Enter your name: ", C.CYAN)).strip()
    if not player_name:
        player_name = "Player"

    while True:
        clear(); banner()
        print(clr(f"\n  Welcome, {player_name}! 👋\n", C.GREEN, C.BOLD))
        print(clr("  1. Start Quiz", C.WHITE))
        print(clr("  2. View Leaderboard", C.WHITE))
        print(clr("  3. Quit\n", C.WHITE))

        choice = get_input(clr("  Choose (1/2/3): ", C.CYAN), valid=["1","2","3"])

        if choice == "3":
            print(clr("\n  Thanks for playing! Goodbye 👋\n", C.CYAN))
            sys.exit()

        if choice == "2":
            show_leaderboard()
            continue

        # Category selection
        clear(); banner()
        categories = list(QUESTIONS.keys())
        print(clr("\n  📂  Choose a Category:\n", C.YELLOW, C.BOLD))
        for i, cat in enumerate(categories, 1):
            count = len(QUESTIONS[cat])
            print(clr(f"    {i}. {cat:<25} ({count} questions)", C.WHITE))
        print()
        cat_idx = get_input(clr("  Enter number: ", C.CYAN),
                            valid=[str(i) for i in range(1, len(categories)+1)])
        category = categories[int(cat_idx) - 1]

        # Difficulty selection
        clear(); banner()
        print(clr("\n  🎯  Choose Difficulty:\n", C.YELLOW, C.BOLD))
        print(clr("    1. Easy    — 20s per question  ×1 multiplier", C.GREEN))
        print(clr("    2. Medium  — 15s per question  ×2 multiplier", C.YELLOW))
        print(clr("    3. Hard    — 10s per question  ×3 multiplier", C.RED))
        print()
        diff_map = {"1": "easy", "2": "medium", "3": "hard"}
        diff_choice = get_input(clr("  Enter number: ", C.CYAN), valid=["1","2","3"])
        difficulty = diff_map[diff_choice]

        # Countdown
        clear(); banner()
        print(clr(f"\n  Starting: {category}  |  {difficulty.upper()}\n", C.CYAN))
        for i in range(3, 0, -1):
            print(clr(f"  {i}...", C.YELLOW, C.BOLD))
            time.sleep(0.9)

        # Run quiz
        score, correct, total = run_quiz(player_name, category, difficulty)
        result_screen(player_name, score, correct, total, category, difficulty)

        again = get_input(clr("  Play again? (y/n): ", C.CYAN), valid=["y","n"])
        if again == "n":
            print(clr(f"\n  Thanks for playing, {player_name}! 🎉\n", C.CYAN))
            sys.exit()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(clr("\n\n  Goodbye! 👋\n", C.CYAN))
        sys.exit()
