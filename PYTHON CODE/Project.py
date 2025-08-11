import random
import json
import os
from typing import Dict, List, Optional
import time

class Item:
    def __init__(self, name: str, item_type: str, value: int, description: str):
        self.name = name
        self.item_type = item_type  # potion, weapon, armor, treasure, key
        self.value = value
        self.description = description

class Enemy:
    def __init__(self, name: str, health: int, attack: int, defense: int, exp: int, loot: List[Item]):
        self.name = name
        self.health = health
        self.max_health = health
        self.attack = attack
        self.defense = defense
        self.exp = exp
        self.loot = loot

class Player:
    def __init__(self, name: str):
        self.name = name
        self.health = 100
        self.max_health = 100
        self.attack = 10
        self.defense = 5
        self.level = 1
        self.experience = 0
        self.gold = 50  # Starting gold
        self.inventory: List[Item] = []
        self.current_room: Optional[Room] = None
        self.equipped_weapon: Optional[Item] = None
        self.equipped_armor: Optional[Item] = None

    def add_item(self, item: Item) -> None:
        if item.item_type == "treasure":
            self.gold += item.value
            print(f"Found {item.name}! Gained {item.value} gold. Total gold: {self.gold}")
        else:
            self.inventory.append(item)
            print(f"Added {item.name} to inventory!")

    def remove_item(self, item: Item) -> None:
        if item in self.inventory:
            self.inventory.remove(item)

    def use_item(self, item_name: str) -> bool:
        for item in self.inventory[:]:  # Copy to avoid modification issues
            if item.name.lower() == item_name.lower():
                if item.item_type == "potion":
                    self.health = min(self.max_health, self.health + item.value)
                    self.remove_item(item)
                    print(f"Used {item.name}. Health restored to {self.health}/{self.max_health}")
                    return True
                elif item.item_type == "weapon":
                    if self.equipped_weapon:
                        self.attack -= self.equipped_weapon.value
                        self.inventory.append(self.equipped_weapon)  # Unequip previous
                    self.equipped_weapon = item
                    self.attack += item.value
                    self.remove_item(item)
                    print(f"Equipped {item.name}. Attack now: {self.attack}")
                    return True
                elif item.item_type == "armor":
                    if self.equipped_armor:
                        self.defense -= self.equipped_armor.value
                        self.inventory.append(self.equipped_armor)
                    self.equipped_armor = item
                    self.defense += item.value
                    self.remove_item(item)
                    print(f"Equipped {item.name}. Defense now: {self.defense}")
                    return True
                # Add more types if needed
        print(f"Item '{item_name}' not found or cannot be used!")
        return False

    def gain_experience(self, exp: int) -> None:
        self.experience += exp
        print(f"Gained {exp} experience points! Total: {self.experience}")
        while self.experience >= self.level * 100:
            self.level_up()

    def level_up(self) -> None:
        self.experience -= self.level * 100
        self.level += 1
        self.max_health += 20
        self.health = self.max_health
        self.attack += 5
        self.defense += 3
        print(f"Level up! Now level {self.level}. Health: {self.health}/{self.max_health}, Attack: {self.attack}, Defense: {self.defense}")

    def display_stats(self) -> None:
        print(f"\n{self.name}'s Stats:")
        print(f"Level: {self.level} | EXP: {self.experience}/{self.level * 100}")
        print(f"Health: {self.health}/{self.max_health}")
        print(f"Attack: {self.attack} | Defense: {self.defense}")
        print(f"Gold: {self.gold}")
        print("Equipped:")
        print(f"  Weapon: {self.equipped_weapon.name if self.equipped_weapon else 'None'}")
        print(f"  Armor: {self.equipped_armor.name if self.equipped_armor else 'None'}")

    def display_inventory(self) -> None:
        if not self.inventory:
            print("Inventory is empty.")
        else:
            print("Inventory:")
            for item in self.inventory:
                print(f"- {item.name}: {item.description}")

class Room:
    def __init__(self, name: str, description: str, is_shop: bool = False):
        self.name = name
        self.description = description
        self.exits: Dict[str, Room] = {}
        self.items: List[Item] = []
        self.enemy: Optional[Enemy] = None
        self.is_shop = is_shop
        self.shop_inventory: List[Item] = [] if is_shop else None

class Game:
    def __init__(self):
        self.player: Optional[Player] = None
        self.rooms: Dict[str, Room] = {}
        self.items = self.create_items()
        self.enemies = self.create_enemies()
        self.create_rooms()
        self.quests = self.create_quests()
        self.completed_quests: List[str] = []

    def create_items(self) -> Dict[str, Item]:
        return {
            "health_potion": Item("Health Potion", "potion", 30, "Restores 30 health."),
            "greater_health_potion": Item("Greater Health Potion", "potion", 60, "Restores 60 health."),
            "sword": Item("Iron Sword", "weapon", 10, "Basic sword (+10 attack)."),
            "great_sword": Item("Great Sword", "weapon", 20, "Powerful sword (+20 attack)."),
            "shield": Item("Wooden Shield", "armor", 5, "Basic shield (+5 defense)."),
            "plate_armor": Item("Plate Armor", "armor", 15, "Heavy armor (+15 defense)."),
            "gold_coin": Item("Gold Coin", "treasure", 10, "Valuable currency."),
            "gold_bag": Item("Bag of Gold", "treasure", 50, "A bag full of gold."),
            "key": Item("Ancient Key", "key", 0, "Unlocks secret doors."),
            "mana_potion": Item("Mana Potion", "potion", 20, "Restores mana (not implemented yet).")
        }

    def create_enemies(self) -> Dict[str, Enemy]:
        return {
            "goblin": Enemy("Goblin", 50, 8, 3, 50, [self.items["gold_coin"]]),
            "orc": Enemy("Orc", 70, 10, 4, 70, [self.items["gold_coin"], self.items["health_potion"]]),
            "troll": Enemy("Troll", 100, 15, 6, 100, [self.items["gold_bag"], self.items["shield"]]),
            "dragon": Enemy("Dragon", 200, 25, 12, 300, [self.items["gold_bag"], self.items["great_sword"], self.items["plate_armor"]]),
            "skeleton": Enemy("Skeleton", 40, 7, 2, 40, [self.items["gold_coin"]])
        }

    def create_rooms(self) -> None:
        entrance = Room("Entrance", "A dimly lit cave entrance with echoes of distant drips.")
        hall = Room("Great Hall", "A vast hall lined with ancient statues and flickering torches.")
        treasury = Room("Treasury", "A glittering room filled with treasures and traps.")
        armory = Room("Armory", "Racks of weapons and armor, some rusted, some gleaming.")
        dungeon = Room("Dungeon Cells", "Dark cells with chains and skeletons.")
        library = Room("Ancient Library", "Shelves of dusty tomes and forgotten knowledge.")
        shop = Room("Merchant's Den", "A cozy den where a merchant peddles wares.", is_shop=True)
        boss_room = Room("Dragon's Lair", "A massive chamber with a hoard guarded by a fierce dragon.")
        secret_room = Room("Secret Chamber", "A hidden room with ancient artifacts.", )
        exit_room = Room("Exit", "The way out of the dungeon, leading to freedom.")

        # Exits
        entrance.exits = {"north": hall}
        hall.exits = {"south": entrance, "east": treasury, "west": armory, "north": library}
        treasury.exits = {"west": hall}
        armory.exits = {"east": hall, "south": dungeon}
        dungeon.exits = {"north": armory, "east": shop}
        library.exits = {"south": hall, "secret": secret_room}  # Requires key
        shop.exits = {"west": dungeon}
        secret_room.exits = {"back": library}
        boss_room.exits = {"south": dungeon}  # Maybe lock behind quest
        # Wait, dungeon south to boss? Adjust
        dungeon.exits = {"north": armory, "east": shop, "south": boss_room}
        boss_room.exits = {"north": dungeon, "exit": exit_room}  # After defeating dragon
        exit_room.exits = {}  # End

        # Items
        entrance.items = [self.items["health_potion"]]
        treasury.items = [self.items["gold_bag"], self.items["greater_health_potion"]]
        armory.items = [self.items["sword"], self.items["shield"]]
        library.items = [self.items["mana_potion"]]  # Placeholder
        secret_room.items = [self.items["key"], self.items["great_sword"]]
        shop.shop_inventory = [
            self.items["health_potion"],  # Value as price? Wait, value is effect, need price
            # Oops, items need price for shop. Add price to Item?
        ]

        # To fix shop, add price to Item
        # For simplicity, set price = value * 2 for consumables, etc.
        # But modify Item class? Since creating, can add.

        # Enemies
        hall.enemy = self.enemies["goblin"]
        dungeon.enemy = self.enemies["orc"]
        treasury.enemy = self.enemies["troll"]
        boss_room.enemy = self.enemies["dragon"]
        armory.enemy = self.enemies["skeleton"]

        self.rooms = {
            "entrance": entrance,
            "hall": hall,
            "treasury": treasury,
            "armory": armory,
            "dungeon": dungeon,
            "library": library,
            "shop": shop,
            "boss_room": boss_room,
            "secret_room": secret_room,
            "exit": exit_room
        }

    def create_quests(self) -> Dict[str, Dict]:
        return {
            "defeat_goblin": {"description": "Defeat the goblin in the Great Hall.", "reward": 100, "completed": False},
            "find_key": {"description": "Find the ancient key in the library.", "reward": self.items["greater_health_potion"], "completed": False},
            "defeat_dragon": {"description": "Slay the dragon in its lair.", "reward": "Victory!", "completed": False}
        }

    def check_quest_completion(self) -> None:
        # Example: if hall.enemy defeated, complete defeat_goblin
        if "hall" in self.rooms and not self.rooms["hall"].enemy and "defeat_goblin" not in self.completed_quests:
            self.completed_quests.append("defeat_goblin")
            self.player.gold += self.quests["defeat_goblin"]["reward"]
            print("Quest completed: Defeat the goblin! Reward: 100 gold.")
        # Similarly for others

    def save_game(self, slot: int = 1) -> None:
        save_data = {
            "player": {
                "name": self.player.name,
                "health": self.player.health,
                "max_health": self.player.max_health,
                "attack": self.player.attack,
                "defense": self.player.defense,
                "level": self.player.level,
                "experience": self.player.experience,
                "gold": self.player.gold,
                "inventory": [item.name for item in self.player.inventory],
                "current_room": self.player.current_room.name,
                "equipped_weapon": self.player.equipped_weapon.name if self.player.equipped_weapon else None,
                "equipped_armor": self.player.equipped_armor.name if self.player.equipped_armor else None
            },
            "completed_quests": self.completed_quests,
            # Add more state if needed, like room enemies defeated
            "defeated_enemies": [room.name for room in self.rooms.values() if room.enemy is None]
        }
        filename = f"savegame_{slot}.json"
        with open(filename, "w") as f:
            json.dump(save_data, f)
        print(f"Game saved to {filename}!")

    def load_game(self, slot: int = 1) -> bool:
        filename = f"savegame_{slot}.json"
        if not os.path.exists(filename):
            print(f"No save file found for slot {slot}!")
            return False
        
        with open(filename, "r") as f:
            save_data = json.load(f)
        
        self.player = Player(save_data["player"]["name"])
        self.player.health = save_data["player"]["health"]
        self.player.max_health = save_data["player"]["max_health"]
        self.player.attack = save_data["player"]["attack"]
        self.player.defense = save_data["player"]["defense"]
        self.player.level = save_data["player"]["level"]
        self.player.experience = save_data["player"]["experience"]
        self.player.gold = save_data["player"]["gold"]
        self.player.current_room = self.rooms[save_data["player"]["current_room"]]
        
        for item_name in save_data["player"]["inventory"]:
            if item_name in self.items:
                self.player.inventory.append(self.items[item_name])
            else:
                print(f"Warning: Item {item_name} not found in items dict.")
            
        if save_data["player"]["equipped_weapon"] and save_data["player"]["equipped_weapon"] in self.items:
            self.player.equipped_weapon = self.items[save_data["player"]["equipped_weapon"]]
            self.player.attack += self.player.equipped_weapon.value  # Since base attack saved, add again
        if save_data["player"]["equipped_armor"] and save_data["player"]["equipped_armor"] in self.items:
            self.player.equipped_armor = self.items[save_data["player"]["equipped_armor"]]
            self.player.defense += self.player.equipped_armor.value
        
        self.completed_quests = save_data.get("completed_quests", [])
        for room_name in save_data.get("defeated_enemies", []):
            if room_name in self.rooms:
                self.rooms[room_name].enemy = None
        
        print(f"Game loaded from {filename} successfully!")
        return True

    def combat(self, enemy: Enemy) -> bool:
        print(f"\nA {enemy.name} appears! Prepare for battle.")
        while enemy.health > 0 and self.player.health > 0:
            print(f"\nYour Health: {self.player.health}/{self.player.max_health} | Enemy Health: {enemy.health}/{enemy.max_health}")
            action = input("Choose action: (a)ttack, (i)tem, (f)lee, (s)tats? ").lower()
            
            if action == "a":
                damage = max(0, random.randint(self.player.attack - 5, self.player.attack) - enemy.defense)  # Add randomness
                enemy.health -= damage
                print(f"You attack and deal {damage} damage!")
                
                if enemy.health > 0:
                    enemy_damage = max(0, random.randint(enemy.attack - 5, enemy.attack) - self.player.defense)
                    self.player.health -= enemy_damage
                    print(f"The {enemy.name} attacks and deals {enemy_damage} damage!")
                    
            elif action == "i":
                self.player.display_inventory()
                item_name = input("Enter item name to use (or cancel): ")
                if item_name.lower() != "cancel":
                    self.player.use_item(item_name)
                # No enemy attack after item use
                
            elif action == "f":
                if random.random() < 0.4:  # 40% chance to flee
                    print("You successfully flee the battle!")
                    return False
                else:
                    print("You fail to flee!")
                    enemy_damage = max(0, random.randint(enemy.attack - 5, enemy.attack) - self.player.defense)
                    self.player.health -= enemy_damage
                    print(f"The {enemy.name} attacks and deals {enemy_damage} damage!")
                    
            elif action == "s":
                self.player.display_stats()
                continue  # Show stats without taking turn
            
            time.sleep(1)
            
        if enemy.health <= 0:
            print(f"You have defeated the {enemy.name}!")
            self.player.gain_experience(enemy.exp)
            for item in enemy.loot:
                self.player.add_item(item)
            self.check_quest_completion()
            return True
        return False

    def handle_shop(self) -> None:
        print("Welcome to the shop! What would you like to buy?")
        for idx, item in enumerate(self.player.current_room.shop_inventory, 1):
            price = item.value * 2 if item.item_type == "potion" else item.value * 3  # Example pricing
            print(f"{idx}. {item.name} - {item.description} (Price: {price} gold)")
        choice = input("Enter number to buy (or cancel): ")
        if choice.lower() == "cancel":
            return
        try:
            idx = int(choice) - 1
            item = self.player.current_room.shop_inventory[idx]
            price = item.value * 2 if item.item_type == "potion" else item.value * 3
            if self.player.gold >= price:
                self.player.gold -= price
                self.player.add_item(item)
                print(f"Purchased {item.name} for {price} gold.")
            else:
                print("Not enough gold!")
        except (ValueError, IndexError):
            print("Invalid choice.")

    def play(self) -> None:
        print("Welcome to Enhanced Dungeon Adventure!")
        load = input("Load saved game? (y/n): ").lower() == "y"
        slot = 1
        if load:
            slot_str = input("Enter save slot (1-3): ")
            try:
                slot = int(slot_str)
                if not 1 <= slot <= 3:
                    slot = 1
            except ValueError:
                slot = 1
            if not self.load_game(slot):
                print("Starting new game.")
                self.player = Player(input("Enter your character name: "))
                self.player.current_room = self.rooms["entrance"]
        else:
            self.player = Player(input("Enter your character name: "))
            self.player.current_room = self.rooms["entrance"]

        commands = [
            "move <direction>: Move to another room.",
            "look: Examine the current room.",
            "pickup [item]: Pick up an item (all if no item).",
            "use <item>: Use an item from inventory.",
            "inventory: Show inventory.",
            "stats: Show player stats.",
            "quests: Show active quests.",
            "save [slot]: Save game (slot 1-3).",
            "buy: Buy from shop (if in shop).",
            "help: Show this help.",
            "quit: Exit the game."
        ]

        while self.player.health > 0:
            print("\n" + "=" * 60)
            print(f"Location: {self.player.current_room.name}")
            print(self.player.current_room.description)
            
            if self.player.current_room.items:
                print("Visible items:", ", ".join(item.name for item in self.player.current_room.items))
                
            if self.player.current_room.enemy:
                if not self.combat(self.player.current_room.enemy):
                    # Fled, continue
                    continue
                self.player.current_room.enemy = None
                
            print("Available exits:", ", ".join(self.player.current_room.exits.keys()))
            
            if self.player.current_room.is_shop:
                print("This is a shop. Use 'buy' to purchase items.")
            
            action = input("\nCommand: ").lower().split()
            cmd = action[0] if action else ""
            
            if cmd == "move" and len(action) > 1:
                direction = action[1]
                if direction in self.player.current_room.exits:
                    if direction == "secret" and self.items["key"] not in self.player.inventory:
                        print("The secret door is locked. You need a key.")
                    else:
                        self.player.current_room = self.player.current_room.exits[direction]
                else:
                    print("Invalid direction!")
                    
            elif cmd == "look":
                # Redisplay room info
                print(self.player.current_room.description)
                if self.player.current_room.items:
                    print("Items:", ", ".join(item.name for item in self.player.current_room.items))
                if self.player.current_room.enemy:
                    print(f"Enemy: {self.player.current_room.enemy.name}")
                
            elif cmd == "pickup":
                if len(action) > 1:
                    item_name = " ".join(action[1:])
                    for item in self.player.current_room.items[:]:
                        if item.name.lower() == item_name.lower():
                            self.player.add_item(item)
                            self.player.current_room.items.remove(item)
                            break
                    else:
                        print("Item not found.")
                else:
                    while self.player.current_room.items:
                        item = self.player.current_room.items.pop(0)
                        self.player.add_item(item)
                        
            elif cmd == "use" and len(action) > 1:
                item_name = " ".join(action[1:])
                self.player.use_item(item_name)
                
            elif cmd == "inventory":
                self.player.display_inventory()
                
            elif cmd == "stats":
                self.player.display_stats()
                
            elif cmd == "quests":
                print("Active Quests:")
                for quest, data in self.quests.items():
                    if quest not in self.completed_quests:
                        print(f"- {data['description']}")
                print("Completed Quests:", ", ".join(self.completed_quests) or "None")
                
            elif cmd == "save":
                slot = 1
                if len(action) > 1:
                    try:
                        slot = int(action[1])
                    except ValueError:
                        pass
                self.save_game(slot)
                
            elif cmd == "buy" and self.player.current_room.is_shop:
                self.handle_shop()
                
            elif cmd == "help":
                print("Available Commands:")
                for c in commands:
                    print(c)
                    
            elif cmd == "quit":
                print("Thanks for playing! Goodbye.")
                break
                
            else:
                print("Unknown command. Type 'help' for commands.")
            
            # Check for win condition
            if "defeat_dragon" in self.completed_quests and self.player.current_room.name == "Exit":
                print("\nCongratulations! You have slain the dragon and escaped the dungeon.")
                print("You win!")
                break
        
        if self.player.health <= 0:
            print("\nYou have fallen in battle. Game Over.")

    def init_shop_inventory(self):
        # Called in play or init
        shop = self.rooms["shop"]
        shop.shop_inventory = [
            self.items["health_potion"],
            self.items["greater_health_potion"],
            self.items["sword"],
            self.items["shield"]
        ]

if __name__ == "__main__":
    game = Game()
    game.init_shop_inventory()  # Since shop inventory not in create_rooms
    game.play()