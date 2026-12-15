
OCCUPATION_TO_BEHAVIOR = {
    'student': 'Price Conscious',
    'software engineer': 'Technology Focused',
    'business owner': 'Value Focused',
   
}

DEFAULT_BEHAVIOR = 'Convenience Focused'


def generate_behavior(persona):
    """Add a 'behavior' key to the persona based on occupation."""
    persona['behavior'] = OCCUPATION_TO_BEHAVIOR.get(
        persona['occupation'], DEFAULT_BEHAVIOR
    )
    return persona


if __name__ == "__main__":
    from module1 import generate_persona
    print(generate_behavior(generate_persona()))
