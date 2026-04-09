import tkinter as tk
import customtkinter as ctk
import json
import os
import datetime

TASKS_FILE = "tasks.json"
TEMP_DONE_FILE = "tempDone.json"
DONE_FILE = "done.json"

class RemyBubble:
    def __init__(self):
        # Initial Load & Daily Rollover check
        self.check_daily_rollover()
        self.load_all_data()
        
        # Main Bubble Setup
        self.root = tk.Tk()
        self.root.title("REMY")
        self.root.attributes("-topmost", True)
        self.root.overrideredirect(True)
        self.root.geometry("150x50+100+100") 
        self.root.configure(bg='#1a1a1a')
        
        self.root.bind("<Button-1>", self.start_move)
        self.root.bind("<B1-Motion>", self.do_move)

        self.label = tk.Label(self.root, text="Loading...", 
                             fg="white", bg="#1a1a1a", font=("Helvetica", 10, "bold"), wraplength=140)
        self.label.pack(expand=True, fill="both")
        self.label.bind("<Button-1>", self.open_manager)

        # Start 1-second auto-refresh loop
        self.poll_files()

    def get_today_str(self):
        return datetime.date.today().isoformat()

    def sort_priority(self, task_obj):
        # Maps priority string (e.g., 'h1', 'm3') to a sortable tuple. H=0, M=1, L=2.
        p = task_obj.get("priority", "l5").lower()
        letter_val = {'h': 0, 'm': 1, 'l': 2}.get(p[0], 2)
        try:
            num_val = int(p[1])
        except (IndexError, ValueError):
            num_val = 5
        return (letter_val, num_val)

    def check_daily_rollover(self):
        # Structure of tempDone.json -> {"date": "YYYY-MM-DD", "tasks": [...]}
        if os.path.exists(TEMP_DONE_FILE):
            with open(TEMP_DONE_FILE, "r") as f:
                try:
                    temp_data = json.load(f)
                except json.JSONDecodeError:
                    temp_data = {"date": self.get_today_str(), "tasks": []}
        else:
            temp_data = {"date": self.get_today_str(), "tasks": []}

        today = self.get_today_str()
        if temp_data.get("date") != today:
            # New day! Move temp tasks back to main tasks
            if temp_data.get("tasks"):
                tasks = self.load_json(TASKS_FILE, [])
                tasks.extend(temp_data["tasks"])
                # Sort and save back to tasks.json
                tasks.sort(key=self.sort_priority)
                self.save_json(TASKS_FILE, tasks)
            
            # Reset tempDone for the new day
            self.save_json(TEMP_DONE_FILE, {"date": today, "tasks": []})

    def load_json(self, file_path, default):
        if os.path.exists(file_path):
            try:
                with open(file_path, "r") as f:
                    return json.load(f)
            except json.JSONDecodeError:
                return default
        return default

    def save_json(self, file_path, data):
        with open(file_path, "w") as f:
            json.dump(data, f, indent=4)

    def load_all_data(self):
        self.tasks = self.load_json(TASKS_FILE, [])
        self.tasks.sort(key=self.sort_priority)
        
        self.temp_done_data = self.load_json(TEMP_DONE_FILE, {"date": self.get_today_str(), "tasks": []})
        self.temp_done = self.temp_done_data.get("tasks", [])
        
        self.done = self.load_json(DONE_FILE, [])

    def save_all_data(self):
        self.save_json(TASKS_FILE, self.tasks)
        self.temp_done_data["tasks"] = self.temp_done
        self.temp_done_data["date"] = self.get_today_str()
        self.save_json(TEMP_DONE_FILE, self.temp_done_data)
        self.save_json(DONE_FILE, self.done)

    def get_current_task(self):
        if self.tasks:
            return f"[{self.tasks[0]['priority'].upper()}] {self.tasks[0]['task']}", "tasks"
        elif self.temp_done:
            return f"[TEMP]\n{self.temp_done[0]['task']}", "temp"
        else:
            return "All clear! Take a breather.", "none"

    def poll_files(self):
        # Reloads JSONs and updates UI every 1000ms
        self.load_all_data()
        task_text, _ = self.get_current_task()
        self.label.config(text=task_text)
        self.root.after(1000, self.poll_files)

    def start_move(self, event):
        self.x = event.x
        self.y = event.y

    def do_move(self, event):
        deltax = event.x - self.x
        deltay = event.y - self.y
        x = self.root.winfo_x() + deltax
        y = self.root.winfo_y() + deltay
        self.root.geometry(f"+{x}+{y}")

    def open_manager(self, event=None):
        self.mgr = ctk.CTkToplevel(self.root)
        self.mgr.title("REMY Manager")
        self.mgr.geometry("400x350")
        self.mgr.attributes("-topmost", True)
        ctk.set_appearance_mode("dark")
        
        task_text, source = self.get_current_task()
        
        ctk.CTkLabel(self.mgr, text="Current Task:", font=("Helvetica", 12)).pack(pady=5)
        self.task_display = ctk.CTkLabel(self.mgr, text=task_text, font=("Helvetica", 16, "bold"), wraplength=350)
        self.task_display.pack(pady=10)

        # Action Buttons
        if source != "none":
            btn_frame = ctk.CTkFrame(self.mgr, fg_color="transparent")
            btn_frame.pack(pady=10)
            ctk.CTkButton(btn_frame, text="Done", fg_color="green", width=100, command=self.mark_done).grid(row=0, column=0, padx=5)
            ctk.CTkButton(btn_frame, text="Temp Done", fg_color="orange", width=100, command=self.mark_temp_done).grid(row=0, column=1, padx=5)

        # Add New Task Area
        add_frame = ctk.CTkFrame(self.mgr, fg_color="transparent")
        add_frame.pack(pady=15)
        
        self.new_task_entry = ctk.CTkEntry(add_frame, placeholder_text="Task name...", width=200)
        self.new_task_entry.grid(row=0, column=0, padx=5)
        
        self.priority_entry = ctk.CTkEntry(add_frame, placeholder_text="Pri (e.g. h1)", width=80)
        self.priority_entry.grid(row=0, column=1, padx=5)
        
        ctk.CTkButton(add_frame, text="Add", width=60, command=self.add_task).grid(row=0, column=2, padx=5)

    def mark_done(self):
        _, source = self.get_current_task()
        if source == "tasks" and self.tasks:
            self.done.append(self.tasks.pop(0))
        elif source == "temp" and self.temp_done:
            self.done.append(self.temp_done.pop(0))
            
        self.save_all_data()
        self.mgr.destroy() # The 1s polling will auto-update the bubble

    def mark_temp_done(self):
        _, source = self.get_current_task()
        if source == "tasks" and self.tasks:
            self.temp_done.append(self.tasks.pop(0))
        elif source == "temp" and self.temp_done:
            # Send to back of temp line
            self.temp_done.append(self.temp_done.pop(0))
            
        self.save_all_data()
        self.mgr.destroy()

    def add_task(self):
        new_t = self.new_task_entry.get()
        new_p = self.priority_entry.get() or "l5"
        if new_t:
            self.tasks.append({"task": new_t, "priority": new_p.lower()})
            self.tasks.sort(key=self.sort_priority)
            self.save_all_data()
            self.mgr.destroy()

if __name__ == "__main__":
    app = RemyBubble()
    app.root.mainloop()