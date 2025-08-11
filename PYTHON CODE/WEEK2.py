emotions = []

while True: 
    entry = input("Enter patient's emotional state (or 'X' to stop): ")
    if entry.upper() == "X":
        break 
    emotions.append(entry)

print("Collected emotions:", emotions)