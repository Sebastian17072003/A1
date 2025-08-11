import tkinter as tk
from tkinter import messagebox
import json
import os
import random
from datetime import datetime, timedelta
import time

class VirtualPet:
    def __init__(self, name: str):
        self.name = name
        self.hunger = 50  # 0 (starving) to 100 (full)
        self.happiness = 50  # 0 (sad) to 100 (happy)
        self.health = 100  # 0 (dead) to 100 (healthy)
        self.last_updated = datetime.now()
        self.is_alive = True
        self.level = 1
        self.experience = 0

    def update_needs(self) -> None:
        if not self.is_alive:
            return
        time_elapsed = (datetime.now() - self.last_updated).total_seconds() / 60  # Minutes
        self.last_updated = datetime.now()
        decay_rate = 2 * self.level  # Scales with level
        self.hunger = max(0, self.hunger - time_elapsed * decay_rate)
        self.happiness = max(0, self.happiness - time_elapsed * decay_rate * 0.8)
        self.health = max(0, self.health - time_elapsed * decay_rate * (1 if self.hunger < 20 else 0.5))
        if self.health <= 0:
            self.is_alive = False

    def feed(self) -> None:
        if self.is_alive:
            self.hunger = min(100, self.hunger + 20)
            self.experience += 10
            self.check_level_up()
            print(f"{self.name} has been fed! Hunger: {self.hunger}")

    def play(self) -> None:
        if self.is_alive:
            self.happiness = min(100, self.happiness + 15)
            self.hunger = max(0, self.hunger - 5)
            self.experience += 15
            self.check_level_up()
            print(f"{self.name} played! Happiness: {self.happiness}")

    def care(self) -> None:
        if self.is_alive:
            self.health = min(100, self.health + 10)
            self.happiness = min(100, self.happiness + 5)
            self.experience += 5
            self.check_level_up()
            print(f"{self.name} received care! Health: {self.health}")

    def check_level_up(self) -> None:
        while self.experience >= self.level * 100:
            self.experience -= self.level * 100
            self.level += 1
            self.health = min(100, self.health + 20)
            print(f"{self.name} leveled up to level {self.level}!")

    def get_status(self) -> str:
        if not self.is_alive:
            return f"{self.name} has passed away..."
        status = f"{self.name}'s Status:\n"
        status += f"Level: {self.level} | EXP: {self.experience}/{self.level * 100}\n"
        status += f"Hunger: {int(self.hunger)}/100\n"
        status += f"Happiness: {int(self.happiness)}/100\n"
        status += f"Health: {int(self.health)}/100"
        return status

class PetSimulatorApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Virtual Pet Simulator")
        self.root.geometry("400x600")
        self.pet = None
        self.canvas = None
        self.pet_image = None
        self.animation_id = None
        self.setup_ui()
        self.load_pet()

    def setup_ui(self) -> None:
        # Canvas for pet animation
        self.canvas = tk.Canvas(self.root, width=200, height=200, bg="white")
        self.canvas.pack(pady=20)

        # Pet sprite (simple circle for now)
        self.pet_image = self.canvas.create_oval(80, 80, 120, 120, fill="green")

        # Name entry
        self.name_var = tk.StringVar()
        tk.Label(self.root, text="Pet Name:").pack()
        tk.Entry(self.root, textvariable=self.name_var).pack()

        # Status label
        self.status_label = tk.Label(self.root, text="No pet loaded.", font=("Arial", 12))
        self.status_label.pack(pady=10)

        # Buttons
        tk.Button(self.root, text="Create/Load Pet", command=self.create_or_load_pet).pack(pady=5)
        tk.Button(self.root, text="Feed", command=self.feed_pet).pack(pady=5)
        tk.Button(self.root, text="Play", command=self.play_pet).pack(pady=5)
        tk.Button(self.root, text="Care", command=self.care_pet).pack(pady=5)
        tk.Button(self.root, text="Save", command=self.save_pet).pack(pady=5)
        tk.Button(self.root, text="Quit", command=self.quit).pack(pady=5)

        # Start animation
        self.animate_pet()

    def animate_pet(self) -> None:
        if self.pet and self.pet.is_alive:
            # Simple bounce animation
            self.canvas.move(self.pet_image, random.randint(-5, 5), random.randint(-5, 5))
            # Keep pet in bounds
            coords = self.canvas.coords(self.pet_image)
            if coords[0] < 0 or coords[2] > 200:
                self.canvas.move(self.pet_image, -coords[0] if coords[0] < 0 else 200 - coords[2], 0)
            if coords[1] < 0 or coords[3] > 200:
                self.canvas.move(self.pet_image, 0, -coords[1] if coords[1] < 0 else 200 - coords[3])
            # Update color based on health
            color = "green" if self.pet.health > 50 else "yellow" if self.pet.health > 20 else "red"
            self.canvas.itemconfig(self.pet_image, fill=color)
        self.update_status()
        self.animation_id = self.root.after(100, self.animate_pet)

    def create_or_load_pet(self) -> None:
        name = self.name_var.get().strip()
        if not name:
            messagebox.showerror("Error", "Please enter a pet name!")
            return
        if os.path.exists(f"{name}_pet.json"):
            self.load_pet(name)
        else:
            self.pet = VirtualPet(name)
            self.save_pet()
        self.update_status()

    def save_pet(self) -> None:
        if not self.pet:
            return
        self.pet.update_needs()
        save_data = {
            "name": self.pet.name,
            "hunger": self.pet.hunger,
            "happiness": self.pet.happiness,
            "health": self.pet.health,
            "last_updated": self.pet.last_updated.isoformat(),
            "is_alive": self.pet.is_alive,
            "level": self.pet.level,
            "experience": self.pet.experience
        }
        with open(f"{self.pet.name}_pet.json", "w") as f:
            json.dump(save_data, f)
        print(f"Saved {self.pet.name}'s state.")

    def load_pet(self, name: str = None) -> None:
        if not name and os.path.exists("default_pet.json"):
            name = "default"
        if name and os.path.exists(f"{name}_pet.json"):
            with open(f"{name}_pet.json", "r") as f:
                data = json.load(f)
            self.pet = VirtualPet(data["name"])
            self.pet.hunger = data["hunger"]
            self.pet.happiness = data["happiness"]
            self.pet.health = data["health"]
            self.pet.last_updated = datetime.fromisoformat(data["last_updated"])
            self.pet.is_alive = data["is_alive"]
            self.pet.level = data["level"]
            self.pet.experience = data["experience"]
            self.pet.update_needs()
            self.name_var.set(self.pet.name)
            print(f"Loaded {self.pet.name}'s state.")
        else:
            self.pet = None
            self.status_label.config(text="No pet loaded.")

    def feed_pet(self) -> None:
        if self.pet:
            self.pet.feed()
            self.update_status()

    def play_pet(self) -> None:
        if self.pet:
            self.pet.play()
            self.update_status()

    def care_pet(self) -> None:
        if self.pet:
            self.pet.care()
            self.update_status()

    def update_status(self) -> None:
        if self.pet:
            self.pet.update_needs()
            self.status_label.config(text=self.pet.get_status())
            if not self.pet.is_alive:
                messagebox.showinfo("Game Over", f"{self.pet.name} has passed away.")
                self.root.after_cancel(self.animation_id)
                self.canvas.itemconfig(self.pet_image, fill="grey")

    def quit(self) -> None:
        if self.pet:
            self.save_pet()
        self.root.quit()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = PetSimulatorApp(root)
    root.mainloop()