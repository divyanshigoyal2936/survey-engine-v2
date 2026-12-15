import pandas as pd

from module5 import build_full_persona
from module6 import test_features

LOW_RATING = 2  


def collect_feedback(count=100):
   
    feedback = []
    for i in range(1, count + 1):
        user = build_full_persona()
        for item in test_features(user):
            feedback.append({
                'user': f"User {i}",
                'occupation': user['occupation'],
                'budget': user['budget'],
                'behavior': user['behavior'],
                'feature': item['feature'],
                'rating': item['rating'],
            })
    return feedback


def get_insight(avg_rating):
   
    if avg_rating >= 4:
        return "Highly preferred"
    if avg_rating >= 3:
        return "Moderate interest"
    return "Needs improvement"


def summarize_features(df):
   
    summary = df.groupby('feature')['rating'].agg(['mean', 'count'])
    summary = summary.rename(columns={'mean': 'avg_rating', 'count': 'responses'})
    summary['avg_rating'] = summary['avg_rating'].round(2)
    summary['insight'] = summary['avg_rating'].apply(get_insight)
    return summary.sort_values('avg_rating', ascending=False)


def best_group_for_feature(df, feature):
    
    rows = df[df['feature'] == feature]
    group_avg = rows.groupby('behavior')['rating'].mean().round(2)
    return group_avg.sort_values(ascending=False)


def count_problems(df):
   
    low = df[df['rating'] <= LOW_RATING]
    return low.groupby('feature').size().sort_values(ascending=False)


def suggest_improvements(summary):
   
    tips = []
    for feature, row in summary.iterrows():
        if row['avg_rating'] < 4:
            tips.append(f"Improve '{feature}' (average rating {row['avg_rating']})")
    if not tips:
        tips.append("All features are doing well. Keep them as they are.")
    return tips


def show_text_chart(summary):
    
    print("\nAverage rating per feature:")
    for feature, row in summary.iterrows():
        bar = '#' * int(round(row['avg_rating'] * 4))
        print(f"  {feature:<20} {bar} {row['avg_rating']}")


def show_plotly_chart(summary):
  
    try:
        import plotly.express as px
    except ImportError:
        return None
    data = summary.reset_index()
    return px.bar(data, x='feature', y='avg_rating', range_y=[0, 5],
                  title='Average rating per feature')


def run_dashboard(count=100, show_chart=True):
    
    df = pd.DataFrame(collect_feedback(count))
    summary = summarize_features(df)

    print(f"\n=== Analytics Dashboard ({count} synthetic users) ===")
    print(summary.to_string())

    top_feature = summary.index[0]
    print(f"\nHighest rated feature: {top_feature}")

    print(f"\nWho preferred '{top_feature}' the most (average rating by group):")
    print(best_group_for_feature(df, top_feature).to_string())

    problems = count_problems(df)
    print(f"\nProblems (ratings of {LOW_RATING} or below) per feature:")
    print(problems.to_string() if not problems.empty else "  None")

    improvements = suggest_improvements(summary)
    print("\nSuggested improvements:")
    for tip in improvements:
        print(f"  - {tip}")

    if show_chart:
        show_text_chart(summary)

    return {
        'df': df,
        'summary': summary,
        'top_feature': top_feature,
        'problems': problems,
        'improvements': improvements,
    }


if __name__ == "__main__":
    run_dashboard(100)
