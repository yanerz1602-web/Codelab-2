"""Exercise 1 - Maths Quiz (Tkinter GUI) - fun edition

10 questions per play, three difficulty levels, addition and subtraction.
Scoring: 10 points for a correct first attempt, 5 for a correct second attempt.
"""

import random
import tkinter as tk
from tkinter import messagebox

TOTAL_QUESTIONS = 10

# ---------------------------------------------------------------- look & feel
BG = "#6e0606"          # deep red window background
CARD = "#fff7e6"        # warm cream card
TEXT = "#2b1b6b"
PINK = "#ff4f9a"
GREEN = "#2ecc71"
ORANGE = "#ff9f1c"
RED = "#ff4d4d"
BLUE = "#3a86ff"
YELLOW = "#ffd23f"
FONT = "Comic Sans MS"

PRAISE = ["Awesome!", "Nailed it!", "Brilliant!", "You rock!", "Boom!", "Super!"]

# ---------------------------------------------------------------- game state
state = {
    "level": 1,        # 1 = Easy, 2 = Moderate, 3 = Advanced
    "score": 0,
    "question": 0,     # how many questions have been presented
    "attempt": 1,      # 1 or 2 for the current problem
    "num1": 0,
    "num2": 0,
    "operation": "+",
    "answer": 0,
    "locked": False,   # blocks input while moving to the results screen
}

# ---------------------------------------------------------------- main window
root = tk.Tk()
root.title("Maths Quiz")
root.geometry("520x560")
root.resizable(False, False)
root.configure(bg=BG)

tk.Label(root, text="🧮 MATHS QUIZ 🎉", font=(FONT, 26, "bold"),
         bg=BG, fg=YELLOW).pack(pady=(18, 8))

frame = tk.Frame(root, bg=CARD, padx=25, pady=20,
                 highlightbackground=PINK, highlightthickness=5)
frame.pack(expand=True, fill="both", padx=25, pady=(0, 25))

# widgets that are created on the quiz screen
question_label = None
progress_label = None
score_label = None
feedback_label = None
answer_entry = None
bar_canvas = None


def clearFrame():
    """Remove everything from the current screen."""
    for widget in frame.winfo_children():
        widget.destroy()


def makeButton(parent, text, color, command, width=18, size=14):
    """Create a chunky coloured button that lightens when hovered."""
    hover = lighten(color)
    button = tk.Button(
        parent, text=text, command=command, width=width,
        font=(FONT, size, "bold"), bg=color, fg="white",
        activebackground=hover, activeforeground="white",
        relief="flat", bd=0, padx=10, pady=6, cursor="hand2",
    )
    button.bind("<Enter>", lambda e: button.config(bg=hover))
    button.bind("<Leave>", lambda e: button.config(bg=color))
    return button


def lighten(hex_colour):
    """Return a lighter version of a #rrggbb colour (used for hover effects)."""
    r, g, b = (int(hex_colour[i:i + 2], 16) for i in (1, 3, 5))
    r, g, b = (min(255, c + 40) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def updateProgressBar():
    """Redraw the progress bar to show how many questions are done."""
    bar_canvas.delete("all")
    bar_canvas.create_rectangle(0, 0, 400, 16, fill="#e3dcf5", outline="")
    done = (state["question"] - 1) / TOTAL_QUESTIONS
    bar_canvas.create_rectangle(0, 0, int(400 * done), 16, fill=PINK, outline="")


# ---------------------------------------------------------------- required functions
def displayMenu():
    """Show the difficulty level menu at the start of the quiz."""
    clearFrame()

    tk.Label(frame, text="Pick your challenge!", font=(FONT, 18, "bold"),
             bg=CARD, fg=TEXT).pack(pady=(10, 5))
    tk.Label(frame, text="DIFFICULTY LEVEL", font=(FONT, 12),
             bg=CARD, fg=PINK).pack(pady=(0, 20))

    options = [
        ("🌱  1. Easy", GREEN, 1),
        ("🔥  2. Moderate", ORANGE, 2),
        ("🚀  3. Advanced", RED, 3),
    ]
    for text, colour, level in options:
        makeButton(frame, text, colour,
                   lambda lvl=level: startQuiz(lvl)).pack(pady=8)

    tk.Label(frame, text="\u2753 What maths awaits you? Only one way to find out! \u2753",
             font=(FONT, 11, "italic"), bg=CARD, fg=PINK).pack(side="bottom", pady=(15, 0))
    tk.Label(frame, text="10 questions • 10 pts first try • 5 pts second try",
             font=(FONT, 10), bg=CARD, fg=TEXT).pack(side="bottom")


def randomInt(level):
    """Return a random number whose size depends on the difficulty level.

    Easy     -> single digit  (1-9)
    Moderate -> double digit  (10-99)
    Advanced -> 4-digit       (1000-9999)
    """
    if level == 1:
        return random.randint(1, 9)
    if level == 2:
        return random.randint(10, 99)
    return random.randint(1000, 9999)


def decideOperation():
    """Randomly choose addition or subtraction and return it as a char."""
    return random.choice(["+", "-"])


def displayProblem():
    """Generate and display the next problem, then wait for the user's answer."""
    state["question"] += 1
    state["attempt"] = 1

    state["num1"] = randomInt(state["level"])
    state["num2"] = randomInt(state["level"])
    state["operation"] = decideOperation()

    if state["operation"] == "+":
        state["answer"] = state["num1"] + state["num2"]
    else:
        state["answer"] = state["num1"] - state["num2"]

    progress_label.config(text=f"Question {state['question']} of {TOTAL_QUESTIONS}")
    score_label.config(text=f"⭐ Score: {state['score']}")
    question_label.config(
        text=f"{state['num1']} {state['operation']} {state['num2']} ="
    )
    updateProgressBar()
    answer_entry.delete(0, tk.END)
    answer_entry.focus()


def isCorrect(user_answer, correct_answer, attempt):
    """Check the user's answer, show an appropriate message, return True/False."""
    if user_answer == correct_answer:
        points = 10 if attempt == 1 else 5
        feedback_label.config(
            text=f"✅ {random.choice(PRAISE)} +{points} points", fg="#1e9e55")
        return True

    if attempt == 1:
        feedback_label.config(text="❌ Oops! Try once more 💪", fg=RED)
    else:
        feedback_label.config(
            text=f"😅 Not quite - the answer was {correct_answer}", fg=RED)
    return False


def displayResults():
    """Show the final score out of 100 and the user's rank, then offer a replay."""
    score = state["score"]

    if score > 90:
        rank, emoji, message = "A+", "🏆", "Maths legend!"
    elif score >= 80:
        rank, emoji, message = "A", "🌟", "Fantastic work!"
    elif score >= 70:
        rank, emoji, message = "B", "😎", "Really good!"
    elif score >= 60:
        rank, emoji, message = "C", "🙂", "Nice effort!"
    elif score >= 50:
        rank, emoji, message = "D", "🤔", "Keep practising!"
    else:
        rank, emoji, message = "F", "💪", "Don't give up - try again!"

    clearFrame()
    tk.Label(frame, text=emoji, font=(FONT, 56), bg=CARD).pack(pady=(5, 0))
    tk.Label(frame, text="QUIZ COMPLETE!", font=(FONT, 20, "bold"),
             bg=CARD, fg=TEXT).pack()
    tk.Label(frame, text=f"{score} / 100", font=(FONT, 36, "bold"),
             bg=CARD, fg=PINK).pack(pady=5)
    tk.Label(frame, text=f"Rank: {rank}", font=(FONT, 22, "bold"),
             bg=CARD, fg=BLUE).pack()
    tk.Label(frame, text=message, font=(FONT, 14),
             bg=CARD, fg=TEXT).pack(pady=(5, 10))

    makeButton(frame, "🔄  Play Again", GREEN, displayMenu).pack(pady=4)
    makeButton(frame, "👋  Quit", RED, root.destroy).pack(pady=4)

    root.update_idletasks()   # make sure the results are visible before the popup
    if messagebox.askyesno(
            "Play again?",
            f"You scored {score}/100 (Rank {rank}).\n\nWould you like to play again?"):
        displayMenu()


# ---------------------------------------------------------------- supporting functions
def startQuiz(level):
    """Reset the game state, build the quiz screen and show the first problem."""
    global question_label, progress_label, score_label
    global feedback_label, answer_entry, bar_canvas

    state["level"] = level
    state["score"] = 0
    state["question"] = 0
    state["attempt"] = 1
    state["locked"] = False

    clearFrame()

    top = tk.Frame(frame, bg=CARD)
    top.pack(fill="x")
    progress_label = tk.Label(top, font=(FONT, 12, "bold"), bg=CARD, fg=TEXT)
    progress_label.pack(side="left")
    score_label = tk.Label(top, font=(FONT, 12, "bold"), bg=CARD, fg=ORANGE)
    score_label.pack(side="right")

    bar_canvas = tk.Canvas(frame, width=400, height=16, bg=CARD,
                           highlightthickness=0)
    bar_canvas.pack(pady=(8, 15))

    question_label = tk.Label(frame, font=(FONT, 40, "bold"), bg=CARD, fg=TEXT)
    question_label.pack(pady=10)

    answer_entry = tk.Entry(frame, font=(FONT, 24), width=8, justify="center",
                            bg="white", fg=TEXT, relief="solid", bd=3,
                            highlightthickness=0)
    answer_entry.pack(pady=10)
    answer_entry.bind("<Return>", lambda event: submitAnswer())

    makeButton(frame, "Submit ✨", PINK, submitAnswer, width=12).pack(pady=8)

    feedback_label = tk.Label(frame, text="Type your answer and hit Enter!",
                              font=(FONT, 13, "bold"), bg=CARD, fg=TEXT)
    feedback_label.pack(pady=10)

    displayProblem()


def submitAnswer():
    """Handle the Submit button: validate input, score it, move on if needed."""
    if state["locked"]:
        return

    text = answer_entry.get().strip()

    try:
        user_answer = int(text)
    except ValueError:
        feedback_label.config(text="🔢 Please enter a whole number", fg=ORANGE)
        return

    attempt = state["attempt"]

    if isCorrect(user_answer, state["answer"], attempt):
        state["score"] += 10 if attempt == 1 else 5
        nextQuestion()
    elif attempt == 1:
        state["attempt"] = 2          # one more chance on the same problem
        answer_entry.delete(0, tk.END)
        answer_entry.focus()
    else:
        nextQuestion()                # second wrong answer: no points, move on


def nextQuestion():
    """Show the next problem, or the results once all questions are done."""
    if state["question"] >= TOTAL_QUESTIONS:
        state["locked"] = True
        score_label.config(text=f"⭐ Score: {state['score']}")
        root.after(1500, displayResults)   # brief pause so feedback can be read
    else:
        displayProblem()


# ---------------------------------------------------------------- run
displayMenu()
root.mainloop()
