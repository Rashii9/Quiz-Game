import tkinter as tk
from tkinter import ttk
import json
import random
import os

# ---------------- Load Questions ----------------
with open("questions.json", "r") as f:
    QUESTIONS = json.load(f)

# ---------------- Load or Create High Scores ----------------
if os.path.exists("highscores.json"):
    with open("highscores.json", "r") as f:
        HIGH_SCORES = json.load(f)
else:
    HIGH_SCORES = {cat: 0 for cat in QUESTIONS.keys()}

class QuizApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🌸 Lavender Quiz Game 🌸")
        self.root.geometry("700x500")
        self.root.configure(bg="#E6E6FA")  # Lavender background

        self.score = 0
        self.q_no = 0
        self.questions = []
        self.timer_seconds = 20
        self.timer_id = None
        self.selected_answers = []
        self.category = None

        self.create_start_screen()

    # ---------------- Start Screen ----------------
    def create_start_screen(self):
        self.clear_screen()
        title = tk.Label(self.root, text="🌸 Lavender Quiz Game 🌸", font=("Segoe UI", 22, "bold"), bg="#E6E6FA", fg="#4B0082")
        title.pack(pady=30)

        tk.Label(self.root, text="Select a Category", font=("Segoe UI", 14), bg="#E6E6FA").pack(pady=10)

        for category in QUESTIONS.keys():
            self.create_hover_button(self.root, category, lambda c=category: self.start_quiz(c))

    # ---------------- Start Quiz ----------------
    def start_quiz(self, category):
        self.category = category
        self.score = 0
        self.q_no = 0
        self.selected_answers = []
        self.questions = random.sample(QUESTIONS[category], 10)
        self.show_question()

    # ---------------- Show Question ----------------
    def show_question(self):
        self.clear_screen()
        self.timer_seconds = 20

        # Progress bar
        progress = ttk.Progressbar(self.root, length=500, value=self.q_no, maximum=len(self.questions))
        progress.pack(pady=10)

        # Question number
        tk.Label(self.root, text=f"Q {self.q_no+1} of {len(self.questions)}", font=("Segoe UI", 12, "italic"), bg="#E6E6FA", fg="#4B0082").pack(anchor="ne", padx=20)

        # Question text
        q_data = self.questions[self.q_no]
        tk.Label(self.root, text=q_data["question"], font=("Segoe UI", 16, "bold"), wraplength=650, bg="#E6E6FA").pack(pady=20)

        # Timer display
        self.timer_label = tk.Label(self.root, text=f"⏳ Time left: {self.timer_seconds}s", font=("Segoe UI", 12, "bold"), bg="#E6E6FA", fg="red")
        self.timer_label.pack(pady=5)

        # Options
        for opt in q_data["options"]:
            self.create_hover_button(self.root, opt, lambda o=opt: self.check_answer(o))

        self.start_timer()

    # ---------------- Check Answer ----------------
    def check_answer(self, selected):
        self.root.after_cancel(self.timer_id)  # Stop timer
        correct = self.questions[self.q_no]["answer"]
        self.selected_answers.append((self.questions[self.q_no]["question"], selected, correct))

        if selected == correct:
            self.score += 1
        self.next_question()

    # ---------------- Next Question ----------------
    def next_question(self):
        self.q_no += 1
        if self.q_no < len(self.questions):
            self.show_question()
        else:
            self.show_result()

    # ---------------- Timer ----------------
    def start_timer(self):
        self.update_timer()

    def update_timer(self):
        self.timer_label.config(text=f"⏳ Time left: {self.timer_seconds}s")
        if self.timer_seconds > 0:
            self.timer_seconds -= 1
            self.timer_id = self.root.after(1000, self.update_timer)
        else:
            self.check_answer("No Answer")

    # ---------------- Results ----------------
    def show_result(self):
        self.clear_screen()

        # Save high score
        if self.score > HIGH_SCORES[self.category]:
            HIGH_SCORES[self.category] = self.score
            with open("highscores.json", "w") as f:
                json.dump(HIGH_SCORES, f)

        tk.Label(self.root, text=f"🎯 Your Score: {self.score}/{len(self.questions)}", font=("Segoe UI", 20, "bold"), bg="#E6E6FA", fg="#4B0082").pack(pady=10)
        tk.Label(self.root, text=f"🏆 High Score in {self.category}: {HIGH_SCORES[self.category]}", font=("Segoe UI", 14), bg="#E6E6FA", fg="#4B0082").pack(pady=5)

        self.create_hover_button(self.root, "📜 Review Answers", self.review_answers)
        self.create_hover_button(self.root, "🔄 Play Again", self.create_start_screen)
        self.create_hover_button(self.root, "❌ Exit", self.root.quit)

    # ---------------- Review Screen ----------------
    def review_answers(self):
        self.clear_screen()
        tk.Label(self.root, text="📜 Review Your Answers", font=("Segoe UI", 18, "bold"), bg="#E6E6FA", fg="#4B0082").pack(pady=10)

        canvas = tk.Canvas(self.root, bg="#E6E6FA", highlightthickness=0)
        scroll_y = tk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        frame = tk.Frame(canvas, bg="#E6E6FA")

        for idx, (q, selected, correct) in enumerate(self.selected_answers, start=1):
            color = "green" if selected == correct else "red"
            tk.Label(frame, text=f"Q{idx}: {q}", font=("Segoe UI", 12, "bold"), wraplength=600, bg="#E6E6FA").pack(anchor="w", pady=2)
            tk.Label(frame, text=f"Your Answer: {selected}", font=("Segoe UI", 11), fg=color, bg="#E6E6FA").pack(anchor="w", padx=20)
            tk.Label(frame, text=f"Correct Answer: {correct}", font=("Segoe UI", 11), fg="green", bg="#E6E6FA").pack(anchor="w", padx=20, pady=(0, 5))

        frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=frame, anchor="nw")
        canvas.configure(yscrollcommand=scroll_y.set)

        canvas.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")

        self.create_hover_button(self.root, "⬅ Back to Menu", self.create_start_screen).pack(pady=10)

    # ---------------- Helper Functions ----------------
    def create_hover_button(self, parent, text, command):
        btn = tk.Button(parent, text=text, font=("Segoe UI", 12, "bold"), bg="#9370DB", fg="white", relief="flat", bd=0, width=25, height=2, command=command)
        btn.pack(pady=8)
        btn.bind("<Enter>", lambda e: btn.config(bg="#8A2BE2"))
        btn.bind("<Leave>", lambda e: btn.config(bg="#9370DB"))
        return btn

    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

# ---------------- Run App ----------------
if __name__ == "__main__":
    root = tk.Tk()
    style = ttk.Style()
    style.theme_use("clam")
    app = QuizApp(root)
    root.mainloop()
