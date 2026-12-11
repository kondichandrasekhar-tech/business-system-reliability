"""Business System Reliability: a simple console project (Python 3, no extra libraries)."""

import json
import math
import os

DATA_FILE = "components.json"
HOURS_PER_YEAR = 8760

# MTBF = mean time between failures, MTTR = mean time to repair (both in hours)
SAMPLE_DATA = [
    {"name": "Web Server", "mtbf": 2000, "mttr": 4, "copies": 2},
    {"name": "Database", "mtbf": 3000, "mttr": 6, "copies": 1},
    {"name": "Network", "mtbf": 5000, "mttr": 2, "copies": 1},
]


def load_components():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f:
            return json.load(f)
    return [dict(c) for c in SAMPLE_DATA]


def save_components(components):
    with open(DATA_FILE, "w") as f:
        json.dump(components, f, indent=2)


def availability(c):
    """Share of time the component works, including backup copies."""
    single = c["mtbf"] / (c["mtbf"] + c["mttr"])
    return 1 - (1 - single) ** c["copies"]


def reliability(c, hours):
    """Chance of running for `hours` without failure (no repairs)."""
    single = math.exp(-hours / c["mtbf"])
    return 1 - (1 - single) ** c["copies"]


def read_number(prompt, kind=float):
    while True:
        try:
            value = kind(input(prompt))
            if value > 0 and math.isfinite(value):
                return value
        except ValueError:
            pass
        print("Please enter a valid number greater than 0.")


def show_report(components):
    if not components:
        print("No components. Add one first.")
        return

    hours = read_number("Check reliability for how many hours? ")
    print(f"\n{'Component':<20}{'Copies':>7}{'Availability':>14}{'Reliability':>13}")
    print("-" * 54)

    for c in components:
        print(f"{c['name']:<20}{c['copies']:>7}"
              f"{availability(c):>14.4%}{reliability(c, hours):>13.2%}")

    # The business system needs every component to work (series system)
    total_a = math.prod(availability(c) for c in components)
    total_r = math.prod(reliability(c, hours) for c in components)
    weakest = min(components, key=availability)

    print("-" * 54)
    print(f"System availability : {total_a:.4%}")
    print(f"System reliability  : {total_r:.2%} over {hours:g} hours")
    print(f"Expected downtime   : {(1 - total_a) * HOURS_PER_YEAR:.2f} hours per year")
    print(f"Weakest component   : {weakest['name']}")


def add_component(components):
    name = input("Component name: ").strip()
    if not name:
        print("Name cannot be empty.")
        return
    components.append({
        "name": name,
        "mtbf": read_number("MTBF (hours between failures): "),
        "mttr": read_number("MTTR (hours to repair): "),
        "copies": read_number("Number of copies (1 = no backup): ", int),
    })
    save_components(components)
    print("Component added.")


def remove_component(components):
    name = input("Name to remove: ").strip().lower()
    for c in components:
        if c["name"].lower() == name:
            components.remove(c)
            save_components(components)
            print("Component removed.")
            return
    print("Component not found.")


def main():
    components = load_components()
    actions = {"1": show_report, "2": add_component, "3": remove_component}

    while True:
        print("\n=== Business System Reliability ===")
        print("1. Show report\n2. Add component\n3. Remove component\n4. Exit")
        choice = input("Choose (1-4): ").strip()
        if choice == "4":
            break
        if choice in actions:
            actions[choice](components)
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()
