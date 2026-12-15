
from module1 import generate_persona
from module2 import generate_behavior
from module4 import generate_psychology

ANSWERS = {
    'Price Conscious': 'I would prefer affordable pricing and attractive discounts.',
    'Technology Focused': 'I would prefer advanced features and a smooth digital experience.',
    'Value Focused': 'I would prefer good quality at a fair price.',
    'Convenience Focused': 'I would prefer a simple and convenient application.',
}


def generate_answer(question, persona):
    """Return an answer that matches the persona's behavior."""
    answer = ANSWERS.get(persona['behavior'], ANSWERS['Convenience Focused'])

    
    psychology = persona.get('psychology', {})
    if psychology.get('price_sensitivity') == 'high':
        answer += " Price matters a lot to me."
    if psychology.get('technology_adoption') == 'high':
        answer += " I enjoy trying new technology."
    if psychology.get('brand_loyalty') == 'high':
        answer += " I usually stay with brands I trust."


    if 'delivery' in question.lower():
        answer += " Fast delivery is important."

    return answer


def build_full_persona(persona=None):
    """Persona + behavior + psychology, all in one dictionary."""
    if persona is None:
        persona = generate_persona()
    persona = generate_behavior(persona)
    persona['psychology'] = generate_psychology()
    return persona


if __name__ == "__main__":
    user = build_full_persona()
    question = 'what do you expect from this product?'
    print(user)
    print(generate_answer(question, user))
