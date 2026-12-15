import random

LEVELS = ['low', 'medium', 'high']


def generate_psychology():
    """Random personality traits."""
    return {
        'risk_taking': random.choice(LEVELS),
        'price_sensitivity': random.choice(LEVELS),
        'brand_loyalty': random.choice(LEVELS),
        'technology_adoption': random.choice(LEVELS),
     
    }


if __name__ == "__main__":
    print(generate_psychology())
