import random


features = [
    'free delivery',
    'cash on delivery',
    'AI recommendations',
]


def rate_feature(feature, persona=None):
    """Rating from 1 to 5. If a persona is given, the rating depends on them."""
    rating = random.randint(1, 5)
    if persona:
        behavior = persona.get('behavior')
        if behavior == 'Price Conscious' and feature == 'free delivery':
            rating = random.randint(4, 5)
        if behavior == 'Technology Focused' and feature == 'AI recommendations':
            rating = random.randint(4, 5)
      
    return rating


def test_features(persona=None):
    results = []
    for feature in features:
        results.append({'feature': feature, 'rating': rate_feature(feature, persona)})
    return results


if __name__ == "__main__":
    print(test_features())
