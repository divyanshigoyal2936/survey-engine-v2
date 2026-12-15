import json
import os
from datetime import datetime

from module9 import collect_feedback, summarize_features, suggest_improvements
import pandas as pd

EXPERIMENT_FILE = "experiments.json"


def load_experiments(filename=EXPERIMENT_FILE):
    
    if os.path.exists(filename):
        with open(filename) as f:
            return json.load(f)
    return []


def save_experiments(experiments, filename=EXPERIMENT_FILE):
    with open(filename, "w") as f:
        json.dump(experiments, f, indent=4)


def next_experiment_id(experiments):
   
    if not experiments:
        return 101
    return max(e['experiment_id'] for e in experiments) + 1


def create_experiment(product="Online Shopping App", number_of_users=50):
    
    experiments = load_experiments()

    df = pd.DataFrame(collect_feedback(number_of_users))
    summary = summarize_features(df)
    best = summary.index[0]
    worst = summary.index[-1]

    experiment = {
        'experiment_id': next_experiment_id(experiments),
        'product': product,
        'number_of_users': number_of_users,
        'date': datetime.now().strftime("%Y-%m-%d %H:%M"),
        'status': "Completed",
        'feature_ratings': summary['avg_rating'].to_dict(),
        'best_feature': best,
        'weakest_feature': worst,
        'result': f"{best} received the highest ratings",
        'improvements': suggest_improvements(summary),
    }

    experiments.append(experiment)
    save_experiments(experiments)
    print(f"Experiment {experiment['experiment_id']} saved successfully")
    return experiment


def get_experiment(experiment_id):
   
    for experiment in load_experiments():
        if experiment['experiment_id'] == experiment_id:
            return experiment
    return None


def list_experiments():
    
    experiments = load_experiments()
    if not experiments:
        print("  No experiments saved yet.")
        return
    for e in experiments:
        print(f"  #{e['experiment_id']} | {e['date']} | {e['product']} | "
              f"{e['number_of_users']} users | {e['result']}")


def build_report(experiment):
    """Make a readable text report for one experiment."""
    lines = [
        f"EXPERIMENT REPORT #{experiment['experiment_id']}",
        "=" * 40,
        f"Product : {experiment['product']}",
        f"Date    : {experiment['date']}",
        f"Users   : {experiment['number_of_users']}",
        f"Status  : {experiment['status']}",
        "",
        "Average rating per feature:",
    ]
    for feature, rating in experiment['feature_ratings'].items():
        lines.append(f"  {feature}: {rating}")
    lines += ["", f"Result: {experiment['result']}", "", "Suggested improvements:"]
    for tip in experiment['improvements']:
        lines.append(f"  - {tip}")
    return "\n".join(lines)


def save_report(experiment):
   
    filename = f"report_{experiment['experiment_id']}.txt"
    with open(filename, "w") as f:
        f.write(build_report(experiment))
    print(f"Report saved to {filename}")
    return filename


if __name__ == "__main__":
    exp = create_experiment("Online Shopping App", 50)
    print()
    print(build_report(exp))
    save_report(exp)
