import os
import random
import tkinter as tk
from tkinter import messagebox

BG = "#6e0606"
CARD = "#fff7e6"
TEXT = "#1b2a6b"
PINK = "#ff4f9a"
GREEN = "#2ecc71"
ORANGE = "#ff9f1c"
RED = "#ff4d4d"
YELLOW = "#ffd23f"
FONT = "Comic Sans MS"

def loadJokes():
    here = os.path.dirname(os.path.abspath(__file__))
    paths = [
        os.path.join(here, "randomJokes.txt"),
        os.path.join(here, "resources", "randomJokes.txt"),
    ]

    for path in paths:
        if os.path.exists(path):
            jokes = []
            with open(path, encoding="utf-8") as file:
                for line in file:
                    line = line.strip()
                    if "?" in line:
                        setup, punchline = line.split("?", 1)
                        jokes.append((setup + "?", punchline))
            return jokes

    return []


jokes = loadJokes()
current = {"joke": None}   

def tellJoke():
    if not jokes:
        messagebox.showerror("Oh no!", "Couldn't find randomJokes.txt")
        return

    joke = random.choice(jokes)
    while len(jokes) > 1 and joke == current["joke"]:
        joke = random.choice(jokes)
    current["joke"] = joke

    setup_label.config(text=joke[0])
    punchline_label.config(text="")
    emoji_label.config(text="🤔")
    punchline_button.config(state="normal")  
    next_button.config(state="normal")


def showPunchline():
    if current["joke"]:
        punchline_label.config(text=current["joke"][1])
        emoji_label.config(text="😂")
        punchline_button.config(state="disabled")    


def makeButton(text, colour, command):
    return tk.Button(
        window, text=text, command=command, width=22,
        font=(FONT, 13, "bold"), bg=colour, fg="white",
        activebackground=colour, activeforeground="white",
        disabledforeground="#eeeeee",
        relief="flat", bd=0, pady=6, cursor="hand2",
    )



window = tk.Tk()
window.title("Alexa Joke Assistant")
window.geometry("520x600")
window.resizable(False, False)
window.configure(bg=BG)

tk.Label(window, text="🎤 JOKE TIME 🎉", font=(FONT, 26, "bold"),
         bg=BG, fg=YELLOW).pack(pady=(18, 10))

card = tk.Frame(window, bg=CARD, highlightbackground=PINK, highlightthickness=5,
                padx=15, pady=15)
card.pack(padx=25, fill="x")

emoji_label = tk.Label(card, text="😄", font=(FONT, 40), bg=CARD)
emoji_label.pack()

setup_label = tk.Label(card, text="Press the button to hear a joke!",
                       font=(FONT, 15, "bold"), bg=CARD, fg=TEXT,
                       wraplength=400, height=3)
setup_label.pack(pady=(5, 5))

punchline_label = tk.Label(card, text="", font=(FONT, 15, "bold"), bg=CARD,
                           fg=PINK, wraplength=400, height=3)
punchline_label.pack(pady=(0, 5))

tell_button = makeButton("Alexa tell me a Joke", GREEN, tellJoke)
tell_button.pack(pady=(20, 6))

punchline_button = makeButton("Show Punchline", ORANGE, showPunchline)
punchline_button.config(state="disabled")
punchline_button.pack(pady=6)

next_button = makeButton("Next Joke", PINK, tellJoke)
next_button.config(state="disabled")
next_button.pack(pady=6)

quit_button = makeButton("Quit", RED, window.destroy)
quit_button.pack(pady=6)

window.mainloop()
