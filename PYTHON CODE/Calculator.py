# Get user inputs
title = input("What are you saving for? Enter title: ")
goal = float(input("How much do you need to save? Enter dollars: "))
weeks_to_purchase = int(input("How long before the purchase? Enter weeks: "))
current_savings = float(input("How much do you have already? Enter dollars: "))
weekly_savings = float(input("How much can you save each week? Enter dollars: "))

# this is the first part, Calculate required weekly savings
required_weekly = goal / weeks_to_purchase
print(f"For the [title], you need to save [required_weekly:.1f] dollars a week")

# this is the second part, Calculate total weeks needed based on current savings
remaining_amount = goal - current_savings
total_weeks = remaining_amount / weekly_savings
print(f"Based on current savings, you will need [total_weeks:.1f] weeks to save $[goal]")