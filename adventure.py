import json
import os

def fail_if_not_exist(file):
    if not os.path.exists(file):
        print(f"Missing {file}")
        exit(1)

fail_if_not_exist('inventory.json')
fail_if_not_exist('potions.json')
fail_if_not_exist('destinations.json')

inventory = json.load(open('inventory.json', 'r'))
potions = json.load(open('potions.json', 'r'))
destinations = json.load(open('destinations.json', 'r'))

def ignore_exception(ignore_exception_ex = Exception, default_val = None):
    def dec(function):
        def _dec(*args, **kwargs):
            try:
                return function(*args, **kwargs)
            except ignore_exception_ex:
                return default_val
        return _dec
    return dec

try_parse_int = ignore_exception(ValueError)(int)


def clear():
    print("\n" * 50)


def see_inventory():
    print("And this is your inventory")
    for key, value in inventory.items():
        print(f"{key}: {value}")
    input("\nPress Enter to continue...")


def go_adventuring():
    while True:
        clear()
        print("Ok, here's all the places you can travel to")

        i = 1
        for place in destinations:
            print(f"{i}: {place} (Requires {destinations[place]['requirements'].items().mapping.
                  __str__().strip('{' '}')})")
            i += 1

        print(f"{i}: Back to shop")

        travel_str = input("So, where do you want to go?")

        if try_parse_int(travel_str) is None:
            print("Invalid input")
            input("Press Enter to continue...")
            continue

        travel = int(travel_str) - 1

        if travel == len(destinations):
            print("Farewell, traveler!")
            return

        if travel < 0 or travel > len(destinations):
            print("Invalid input")
            input("Press Enter to continue...")
            continue


        dest = "nowhere"
        i = 0
        for place in destinations:
            if travel == i:
                dest = place
                break
            i += 1

        requirements = destinations[dest]["requirements"]
        rewards = destinations[dest]["rewards"]

        # First is for checking requirements
        if not all(inventory[requirement] >= requirements[requirement] for requirement in requirements):
            print("Sorry, you don't have the right potions for this adventure.")
            input("Press Enter to continue...")
            continue

        # Once we meet the requirements, then we go ahead and subtract from our inventory
        for requirement in requirements:
            inventory[requirement] -= requirements[requirement]

        print(destinations[dest]["success"])

        for reward in rewards:
            print(f"You found {rewards[reward]} {reward}!")
            print(f"{reward} has been added to your inventory!")
            inventory[reward] += rewards[reward]

        see_inventory()


def brew_potions():
    print("Ok, here's what you can brew")
    print("1: Fire Resistance potion")
    print("2: Time Slow potion")
    brw_ptn = input("So what do you want to brew?")

    if brw_ptn == "1":
        if inventory["Magical Herb"] >= 1 and inventory["Red Sand"] >= 1:
            clear()
            print("You have brewed a fire resistance potion!")
            inventory["Fire Resistance Potion"] += 1
            inventory["Magical Herb"] -= 1
            inventory["Red Sand"] -= 1
            print("Fire Resistance Potion was added to you inventory")
            see_inventory()
        else:
            print("You do not have the correct ingredients for this!")
            input("\nPress Enter to Continue...")

    elif brw_ptn == "2":
        if inventory["Mystic Ash"] >= 1 and inventory["Speed Potions"] >= 1:
            clear()
            print("You have brewed the legendary Time Slow Potion!")
            inventory["Time Slow Potion"] += 1
            inventory["Mystic Ash"] -= 1
            inventory["Speed Potion"] -= 1
            print("Time Slow Potion was added to your inventory!")
            see_inventory()
        else:
            print("You do not have the correct ingredients for this!")
            input("\nPress Enter to Continue...")

    else:
        print("Answer must be 1/2")
        input("\nPress Enter to Continue...")

def get_potion(potion_str):
    """
    Gets a potion from the potions list
    :param potion_str: The input string
    :return: An index of the potion, the name of the potion, and its cost.
             -1 returns as an error.
             -2 tells the game to go back an option.
    """
    if try_parse_int(potion_str) is None:
        print("Invalid input")
        input("Press Enter to continue...")
        return -1, "none", 0

    potion = int(potion_str) - 1

    if potion == len(potions):
        clear()
        print("Ok")
        return -2, "out", 0

    if potion > len(potions) or potion < 0:
        print(f"must be 1-{len(potions) + 1}")
        input("\nPress Enter to continue...")
        return -1, "none", 0

    name = potions[potion][0]
    cost = potions[potion][1]
    return potion, name, cost


def buy_potions():
    while True:
        clear()
        print("Alright, here are the options")

        i = 1
        for item,cost in potions:
            print(f"{i}: {item} for {cost} gold")
            i += 1

        print(f"{len(potions)+1}: Back to menu")
        buy_ptn_str = input("So, which one do you want?")

        (index, name, cost) = get_potion(buy_ptn_str)
        if index == -1:
            continue

        if index == -2:
            break

        if inventory["Coins"] >= cost:
            clear()

            for key in inventory.keys():
                if key.startswith(name):
                    inventory[key] += 1
                    inventory["Coins"] -= cost
                    print(f"Thank you! Here's your {name}.")
                    see_inventory()
        else:
            print("Sorry, you don't have enough coins.")
            input("\nPress Enter to continue...")
            continue


def sell_potions():
    while True:
        clear()
        print("Ok, these are all the potions we take")

        i = 1
        for item,cost in potions:
            print(f"{i}: {item} (Worth {cost} gold)")
            i += 1

        print(f"{len(potions)+1}: Back to menu")
        sel_ptn_str = input("What do you want to sell? ")

        (index, name, cost) = get_potion(sel_ptn_str)

        if index == -1:
            continue

        if index == -2:
            break

        for key in inventory.keys():
            if not key.startswith(name):
                continue

            if inventory[key] <= 0:
                print("Sorry, you don't have this potion.")
                input("Press Enter to continue...")
                continue

            inventory[key] -= 1
            inventory["Coins"] += cost


# Because we have identified methods in the list of options, we must leave it
# here below the methods, else they will be undefined
options = {
    "Buy Potions": buy_potions,
    "Sell Potions": sell_potions,
    "See Inventory": see_inventory,
    "Brew": brew_potions,
    "Go Adventure": go_adventuring
}

while True:
    clear()
    print("Welcome to Hogrind's potion shop!")

    i = 1
    for option in options.keys():
        print(f"{i}: {option}")
        i += 1

    print(f"{len(options)+1}: Quit")
    menu_opt = input("So what would you like to do? ")

    if try_parse_int(menu_opt) is None:
        print("Invalid input")
        input("\nPress Enter to continue...")
        continue

    opt = int(menu_opt) - 1

    if opt == len(options):
        clear()
        confirm = input("Are you sure you want to exit? [yes/no]")
        if confirm == "yes":
            break

        if confirm == "no":
            print("Ok")
            input("\nPress Enter to continue...")

    i = 0
    for option in options.keys():
        if opt == i:
            options[option]()
            break
        i += 1