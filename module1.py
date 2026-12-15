import random

OCCUPATIONS = ['student', 'software engineer', 'business owner', 'teacher', 'homemaker']
INTERESTS = ['technology', 'shopping', 'education', 'finance', 'healthcare']
BUDGETS = ['low', 'medium', 'high']


def generate_persona():
    """Make a RANDOM fake customer."""
    return {
        'name': f"user_{random.randint(100, 999)}",
        'age': random.randint(18, 60),
        'occupation': random.choice(OCCUPATIONS),
        'interests': random.choice(INTERESTS),
        'budget': random.choice(BUDGETS),
    }


def create_custom_persona():
    """Make a customer using YOUR OWN answers (typed in the terminal)."""
    print("\n--- Create your own persona ---")
    name = input("Name: ").strip() or "custom_user"

    age_text = input("Age (18-60): ").strip()
    age = int(age_text) if age_text.isdigit() else 25

    print("Occupations:", ", ".join(OCCUPATIONS))
    occupation = input("Occupation: ").strip().lower()
    if occupation not in OCCUPATIONS:
        print("Not in list, using 'student'.")
        occupation = 'student'

    print("Interests:", ", ".join(INTERESTS))
    interests = input("Interest: ").strip().lower()
    if interests not in INTERESTS:
        print("Not in list, using 'technology'.")
        interests = 'technology'

    budget = input("Budget (low/medium/high): ").strip().lower()
    if budget not in BUDGETS:
        print("Not valid, using 'medium'.")
        budget = 'medium'

    return {
        'name': name,
        'age': age,
        'occupation': occupation,
        'interests': interests,
        'budget': budget,
    }


if __name__ == "__main__":
    print(generate_persona())
