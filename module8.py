

from module5 import build_full_persona, generate_answer
from module6 import test_features
from module7 import run_journey


INTERVIEW_QUESTIONS = [
    "What do you expect from this product?",
    "How important is delivery speed to you?",
    "What would make you stop using a shopping app?",
]


def persona_agent(persona=None):
    """Create a FULL persona (basic info + behavior + psychology)."""
    return build_full_persona(persona)


def interview_agent(user, questions=None):
    """Ask the user every question and return all question/answer pairs."""
    questions = questions or INTERVIEW_QUESTIONS
    return [{'question': q, 'answer': generate_answer(q, user)} for q in questions]


def product_testing_agent(user):
    """Rate each feature FOR THIS USER (their persona changes the rating)."""
    return test_features(user)


def journey_agent(user):
    """Simulate the customer journey, including drop-off."""
    return run_journey(user)


def analytics_agent(user, interview, testing, journey):
    """Turn raw results into insights and recommendations for the product manager."""
    insights, recommendations = [], []

    # Feature ratings
    best = max(testing, key=lambda item: item['rating'])
    worst = min(testing, key=lambda item: item['rating'])
    average = sum(item['rating'] for item in testing) / len(testing)
    insights.append(f"Average feature rating is {average:.1f}/5.")
    insights.append(f"Favourite feature: {best['feature']} ({best['rating']}/5).")
    if worst['rating'] <= 2:
        insights.append(f"Weakest feature: {worst['feature']} ({worst['rating']}/5).")
        recommendations.append(f"Improve or rethink '{worst['feature']}' for {user['behavior']} users.")

    # Journey
    if journey['completed']:
        insights.append(f"Bought successfully in {journey['total_seconds']}s.")
    else:
        insights.append(f"Left the app at '{journey['dropped_at']}'.")
        recommendations.append(f"Reduce friction at '{journey['dropped_at']}' (simplify the step).")

    # Personality-based advice
    psych = user.get('psychology', {})
    if psych.get('price_sensitivity') == 'high':
        recommendations.append("Show discounts and offers early - this user is very price sensitive.")
    if psych.get('technology_adoption') == 'low':
        recommendations.append("Offer simple payment options (e.g. cash on delivery).")
    if psych.get('brand_loyalty') == 'high':
        recommendations.append("Use loyalty rewards to keep this user.")

    # Interview keywords
    all_answers = " ".join(item['answer'].lower() for item in interview)
    if 'delivery' in all_answers:
        insights.append("Delivery speed came up in the interview.")

    return {
        'average_rating': round(average, 2),
        'best_feature': best['feature'],
        'worst_feature': worst['feature'],
        'insights': insights,
        'recommendations': recommendations or ["No major issues found for this user."],
    }


def main_orchestrator(persona=None):
    """Run every agent in order and combine their results."""
    trace = []   # a simple log of which agent ran

    user = persona_agent(persona)
    trace.append("Persona Agent: created " + user['name'])

    interview = interview_agent(user)
    trace.append(f"Interview Agent: asked {len(interview)} questions")

    testing = product_testing_agent(user)
    trace.append(f"Product Testing Agent: rated {len(testing)} features")

    journey = journey_agent(user)
    outcome = "purchase completed" if journey['completed'] else "dropped at " + journey['dropped_at']
    trace.append("Journey Agent: " + outcome)

    analytics = analytics_agent(user, interview, testing, journey)
    trace.append("Analytics Agent: wrote insights")

    return {
        'persona': user,
        'interview': interview,
        'testing': testing,
        'journey': journey,
        'analytics': analytics,
        'trace': trace,
    }


def print_report(result):
    """Pretty-print one orchestrator result."""
    user = result['persona']
    print(f"\n===== Multi-Agent Report: {user['name']} =====")
    print(f"{user['age']} yrs | {user['occupation']} | {user['behavior']} | budget: {user['budget']}")

    print("\nAgent trace:")
    for line in result['trace']:
        print("  -", line)

    print("\nInterview:")
    for item in result['interview']:
        print(f"  Q: {item['question']}\n  A: {item['answer']}\n")

    print("Feature ratings:")
    for item in result['testing']:
        print(f"  {item['feature']}: {item['rating']}/5")

    journey = result['journey']
    print("\nJourney:", " -> ".join(entry['step'] for entry in journey['log']))
    print("Result:", "PURCHASE COMPLETED" if journey['completed'] else f"LEFT at {journey['dropped_at']}")

    print("\nInsights:")
    for line in result['analytics']['insights']:
        print("  *", line)
    print("\nRecommendations:")
    for line in result['analytics']['recommendations']:
        print("  >", line)



def run_panel(count=50):
    """Run the orchestrator for many personas and summarise for a product manager."""
    feature_totals, drops, advice = {}, {}, {}
    completed = 0

    for _ in range(count):
        result = main_orchestrator()

        for item in result['testing']:
            feature_totals.setdefault(item['feature'], []).append(item['rating'])
        if result['journey']['completed']:
            completed += 1
        else:
            step = result['journey']['dropped_at']
            drops[step] = drops.get(step, 0) + 1
        for tip in result['analytics']['recommendations']:
            advice[tip] = advice.get(tip, 0) + 1

    print(f"\n===== Panel Summary ({count} synthetic users) =====")
    print(f"Purchases completed: {completed}/{count} ({completed / count:.0%})")

    print("\nAverage feature rating:")
    for feature, ratings in sorted(feature_totals.items(), key=lambda x: -sum(x[1]) / len(x[1])):
        print(f"  {feature:<22} {sum(ratings) / len(ratings):.2f}/5")

    if drops:
        top_step = max(drops, key=drops.get)
        print(f"\nBiggest drop-off step: {top_step} ({drops[top_step]} users)")

    print("\nTop recommendations:")
    for tip, number in sorted(advice.items(), key=lambda x: -x[1])[:3]:
        print(f"  [{number} users] {tip}")

    return {'completed': completed, 'total': count, 'drops': drops}


if __name__ == "__main__":
    print_report(main_orchestrator())
    run_panel(50)