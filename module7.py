

import random

from module5 import build_full_persona


BASE_JOURNEY = [
    "Open Application",
    "Search Product",
    "Compare Prices",
    "Add to Cart",
    "Checkout",
    "Payment",
]

BEHAVIOR_EXTRA_STEPS = {
    'Price Conscious': ("Check Discounts", "Search Product"),
    'Technology Focused': ("Read Product Specs", "Search Product"),
    'Value Focused': ("Read Reviews", "Compare Prices"),
    'Convenience Focused': ("Use Saved Address", "Checkout"),
}


def insert_after(journey, after_step, new_step):
    """Put new_step right after after_step (skip if it is already there)."""
    if new_step in journey:
        return
    journey.insert(journey.index(after_step) + 1, new_step)


def simulate_journey(persona):
    """Return the list of steps this persona will follow."""
    journey = list(BASE_JOURNEY)

    # FIX: budgets are stored in lowercase ('low'), so compare in lowercase.
    budget = str(persona.get('budget', '')).lower()
    behavior = persona.get('behavior')

    # Low budget -> always checks discounts (your original rule)
    if budget == 'low':
        insert_after(journey, "Search Product", "Check Discounts")

    # NEW: behavior decides one extra step
    if behavior in BEHAVIOR_EXTRA_STEPS:
        new_step, after_step = BEHAVIOR_EXTRA_STEPS[behavior]
        insert_after(journey, after_step, new_step)

    # NEW: high budget users look at premium options
    if budget == 'high':
        insert_after(journey, "Compare Prices", "View Premium Options")

    return journey



BASE_DROP_CHANCE = {
    "Open Application": 0.02,
    "Search Product": 0.05,
    "Compare Prices": 0.10,
    "Add to Cart": 0.12,
    "Checkout": 0.15,
    "Payment": 0.10,
}
DEFAULT_DROP_CHANCE = 0.03 


def drop_chance(step, persona, visited):
    """Chance that this persona quits at this step (personality changes it)."""
    chance = BASE_DROP_CHANCE.get(step, DEFAULT_DROP_CHANCE)
    psych = persona.get('psychology', {})

    # Price-sensitive people leave when money steps feel expensive...
    if psych.get('price_sensitivity') == 'high' and step in ("Compare Prices", "Checkout", "Payment"):
        chance += 0.10
    # ...but finding a discount earlier makes them less likely to quit at checkout.
    if "Check Discounts" in visited and step == "Checkout":
        chance -= 0.07
    # Loyal users do not shop around, so they rarely leave while comparing.
    if psych.get('brand_loyalty') == 'high' and step == "Compare Prices":
        chance -= 0.05
    # Low tech comfort or low risk-taking -> nervous about paying online.
    if step == "Payment":
        if psych.get('technology_adoption') == 'low':
            chance += 0.08
        if psych.get('risk_taking') == 'low':
            chance += 0.05

    return max(0.0, min(0.9, chance))


def seconds_for_step(persona):
    """Random time (seconds) a user spends on one step."""
    seconds = random.randint(5, 40)
    tech = persona.get('psychology', {}).get('technology_adoption')
    if tech == 'high':
        seconds = int(seconds * 0.7)   # comfortable -> faster
    elif tech == 'low':
        seconds = int(seconds * 1.5)   # less comfortable -> slower
    return max(seconds, 1)


def run_journey(persona):
    """Walk the journey step by step. Returns a result dictionary."""
    steps = simulate_journey(persona)
    visited, log, total_time = [], [], 0
    dropped_at = None

    for step in steps:
        seconds = seconds_for_step(persona)
        total_time += seconds
        visited.append(step)

        if random.random() < drop_chance(step, persona, visited):
            log.append({'step': step, 'seconds': seconds, 'status': 'DROPPED OFF'})
            dropped_at = step
            break
        log.append({'step': step, 'seconds': seconds, 'status': 'done'})

    return {
        'steps_planned': steps,
        'log': log,
        'completed': dropped_at is None,
        'dropped_at': dropped_at,
        'total_seconds': total_time,
    }


def print_journey(persona, result):
    print(f"\nJourney for {persona['name']} "
          f"({persona['behavior']}, budget: {persona['budget']})")
    for number, entry in enumerate(result['log'], start=1):
        print(f"  {number}. {entry['step']:<22} {entry['seconds']:>3}s  {entry['status']}")
    if result['completed']:
        print(f"  -> PURCHASE COMPLETED in {result['total_seconds']}s")
    else:
        print(f"  -> LEFT at '{result['dropped_at']}' after {result['total_seconds']}s")


def funnel_report(count=200):
    """Simulate many random customers and show where they are lost."""
    reached = {}        # step -> how many users got to it
    dropped = {}        # step -> how many users quit there
    by_behavior = {}    # behavior -> [completed, total]
    completed_times = []

    for _ in range(count):
        persona = build_full_persona()
        result = run_journey(persona)

        for entry in result['log']:
            reached[entry['step']] = reached.get(entry['step'], 0) + 1
        if result['dropped_at']:
            dropped[result['dropped_at']] = dropped.get(result['dropped_at'], 0) + 1

        stats = by_behavior.setdefault(persona['behavior'], [0, 0])
        stats[1] += 1
        if result['completed']:
            stats[0] += 1
            completed_times.append(result['total_seconds'])

    done = sum(s[0] for s in by_behavior.values())

    print(f"\n===== Funnel Report ({count} simulated customers) =====")
    print(f"Purchases completed: {done}/{count} ({done / count:.0%})")
    if completed_times:
        print(f"Average time to buy: {sum(completed_times) / len(completed_times):.0f}s")

    print("\nWhere customers were lost:")
    for step, lost in sorted(dropped.items(), key=lambda item: -item[1]):
        print(f"  {step:<22} {lost:>3} users  {'#' * (lost * 30 // count)}")

    print("\nCompletion rate by behavior:")
    for behavior, (ok, total) in sorted(by_behavior.items()):
        print(f"  {behavior:<20} {ok}/{total} ({ok / total:.0%})")

    return {'completed': done, 'total': count, 'dropped': dropped, 'by_behavior': by_behavior}


if __name__ == "__main__":
    user = build_full_persona()
    print(user)
    print(simulate_journey(user))
    print_journey(user, run_journey(user))
    funnel_report(200)