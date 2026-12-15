

import json
import os
import sys
import threading
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

import pandas as pd
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent
os.chdir(BASE_DIR)
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from module1 import BUDGETS, INTERESTS, OCCUPATIONS, generate_persona
from module2 import DEFAULT_BEHAVIOR, OCCUPATION_TO_BEHAVIOR, generate_behavior
from module3 import UserMemory
from module4 import LEVELS, generate_psychology
from module5 import ANSWERS, build_full_persona, generate_answer
from module6 import features as PRODUCT_FEATURES, test_features
from module7 import (
    BASE_JOURNEY,
    BEHAVIOR_EXTRA_STEPS,
    drop_chance,
    run_journey,
    simulate_journey,
)
from module8 import INTERVIEW_QUESTIONS, main_orchestrator
from module9 import (
    LOW_RATING,
    best_group_for_feature,
    collect_feedback,
    count_problems,
    get_insight,
    suggest_improvements,
    summarize_features,
)
from module10 import (
    build_report,
    create_experiment,
    get_experiment,
    load_experiments,
    save_report,
)

REGISTRY_FILE = BASE_DIR / "personas_registry.json"
STATIC_DIR = BASE_DIR / "static"

LEVEL_SCORE = {"low": 1, "medium": 2, "high": 3}

CREATION_SOURCES = [
    "random",
    "custom",
    "batch",
    "panel",
    "funnel",
    "dashboard",
    "experiment",
]

app = FastAPI(title="Synthetic Survey Engine v2 — Web Research Studio")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

state_lock = threading.Lock()


class CustomPersonaRequest(BaseModel):
    name: str = "Custom_User"
    age: int = Field(default=28, ge=18, le=60)
    occupation: str = "student"
    interests: str = "technology"
    budget: str = "medium"
    psychology: Optional[Dict[str, str]] = None


class PreviewPersonaRequest(BaseModel):
    name: str = "Preview_User"
    age: int = Field(default=28, ge=18, le=60)
    occupation: str = "student"
    interests: str = "technology"
    budget: str = "medium"
    psychology: Optional[Dict[str, str]] = None


class BatchPersonaRequest(BaseModel):
    count: int = Field(default=25, ge=1, le=500)


class InterviewRequest(BaseModel):
    question: str


class CountRequest(BaseModel):
    count: int = Field(default=100, ge=10, le=1000)


class ExperimentRequest(BaseModel):
    product: str = "Online Shopping App"
    number_of_users: int = Field(default=50, ge=10, le=500)


def load_registry() -> List[Dict]:
    if REGISTRY_FILE.exists():
        try:
            with open(REGISTRY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
        except Exception:
            return []
    return []


def save_registry(registry: List[Dict]) -> None:
    with open(REGISTRY_FILE, "w", encoding="utf-8") as f:
        json.dump(registry, f, indent=2)


def compute_persona_indexes(persona: Dict, feature_results: Optional[List[Dict]] = None) -> Dict:
    """Compute live quantitative indexes for a persona."""
    steps = simulate_journey(persona)
    visited = []
    survival_prob = 1.0
    step_details = []

    budget = str(persona.get("budget", "")).lower()
    behavior = persona.get("behavior", DEFAULT_BEHAVIOR)
    extra_rule_steps = {}
    if budget == "low":
        extra_rule_steps["Check Discounts"] = "Budget = low"
    if behavior in BEHAVIOR_EXTRA_STEPS:
        extra_step, _ = BEHAVIOR_EXTRA_STEPS[behavior]
        extra_rule_steps.setdefault(extra_step, f"Behavior = {behavior}")
    if budget == "high":
        extra_rule_steps["View Premium Options"] = "Budget = high"

    for step in steps:
        visited.append(step)
        dc = drop_chance(step, persona, visited)
        survival_prob *= (1.0 - dc)
        step_details.append(
            {
                "step": step,
                "is_base": step in BASE_JOURNEY,
                "reason": extra_rule_steps.get(step, "Core Journey Step"),
                "drop_chance_pct": round(dc * 100, 1),
            }
        )

    conversion_index = round(survival_prob * 100, 1)
    friction_risk_index = round((1.0 - survival_prob) * 100, 1)

    psych = persona.get("psychology", {})
    tech_score = LEVEL_SCORE.get(psych.get("technology_adoption", "medium"), 2)
    price_score = LEVEL_SCORE.get(psych.get("price_sensitivity", "medium"), 2)
    loyalty_score = LEVEL_SCORE.get(psych.get("brand_loyalty", "medium"), 2)
    risk_score = LEVEL_SCORE.get(psych.get("risk_taking", "medium"), 2)

    if feature_results is None:
        feature_results = test_features(persona)
    avg_feature = round(
        sum(item["rating"] for item in feature_results) / max(len(feature_results), 1), 2
    )
    feature_acceptance_index = round((avg_feature / 5.0) * 100, 1)

    return {
        "conversion_index": conversion_index,
        "friction_risk_index": friction_risk_index,
        "feature_acceptance_index": feature_acceptance_index,
        "avg_feature_rating": avg_feature,
        "tech_readiness_index": round((tech_score / 3.0) * 100, 1),
        "price_sensitivity_index": round((price_score / 3.0) * 100, 1),
        "brand_loyalty_index": round((loyalty_score / 3.0) * 100, 1),
        "risk_appetite_index": round((risk_score / 3.0) * 100, 1),
        "journey_steps": step_details,
        "feature_ratings": feature_results,
    }


def register_persona(
    persona: Dict,
    source: str,
    indexes: Optional[Dict] = None,
    persist: bool = True,
) -> Dict:
   
    global next_persona_seq
    if indexes is None:
        indexes = compute_persona_indexes(persona)

    entry = {
        "id": next_persona_seq,
        "source": source,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "name": persona.get("name"),
        "age": persona.get("age"),
        "occupation": persona.get("occupation"),
        "interests": persona.get("interests"),
        "budget": persona.get("budget"),
        "behavior": persona.get("behavior"),
        "psychology": persona.get("psychology", {}),
        "conversion_index": indexes["conversion_index"],
        "friction_risk_index": indexes["friction_risk_index"],
        "avg_feature_rating": indexes["avg_feature_rating"],
    }
    next_persona_seq += 1
    persona_registry.append(entry)
    if persist:
        save_registry(persona_registry)
    return entry


def build_registry_analytics() -> Dict:
   
    total = len(persona_registry)
    by_source = {src: 0 for src in CREATION_SOURCES}
    by_behavior: Dict[str, int] = {}
    by_occupation: Dict[str, int] = {}
    by_interest: Dict[str, int] = {}
    by_budget: Dict[str, int] = {"low": 0, "medium": 0, "high": 0}
    age_buckets = {"18-25": 0, "26-35": 0, "36-45": 0, "46-60": 0}
    psych_totals = {
        "risk_taking": 0.0,
        "price_sensitivity": 0.0,
        "brand_loyalty": 0.0,
        "technology_adoption": 0.0,
    }
    conv_sum = 0.0
    feat_sum = 0.0

    for p in persona_registry:
        src = p.get("source", "random")
        by_source[src] = by_source.get(src, 0) + 1

        beh = p.get("behavior", DEFAULT_BEHAVIOR)
        by_behavior[beh] = by_behavior.get(beh, 0) + 1

        occ = p.get("occupation", "unknown")
        by_occupation[occ] = by_occupation.get(occ, 0) + 1

        intr = p.get("interests", "unknown")
        by_interest[intr] = by_interest.get(intr, 0) + 1

        bud = str(p.get("budget", "medium")).lower()
        by_budget[bud] = by_budget.get(bud, 0) + 1

        age = int(p.get("age", 25))
        if age <= 25:
            age_buckets["18-25"] += 1
        elif age <= 35:
            age_buckets["26-35"] += 1
        elif age <= 45:
            age_buckets["36-45"] += 1
        else:
            age_buckets["46-60"] += 1

        psych = p.get("psychology", {})
        for k in psych_totals:
            psych_totals[k] += (LEVEL_SCORE.get(psych.get(k, "medium"), 2) / 3.0) * 100.0

        conv_sum += float(p.get("conversion_index", 50.0))
        feat_sum += float(p.get("avg_feature_rating", 3.0))

    denom = max(total, 1)
    cohort_radar = {k: round(v / denom, 1) for k, v in psych_totals.items()}
    cohort_radar["conversion_index"] = round(conv_sum / denom, 1)
    cohort_radar["feature_acceptance_index"] = round(((feat_sum / denom) / 5.0) * 100.0, 1)

    return {
        "total_personas": total,
        "interactive_personas": by_source.get("random", 0) + by_source.get("custom", 0),
        "simulated_personas": total - (by_source.get("random", 0) + by_source.get("custom", 0)),
        "by_source": by_source,
        "by_behavior": by_behavior,
        "by_occupation": by_occupation,
        "by_interest": by_interest,
        "by_budget": by_budget,
        "age_buckets": age_buckets,
        "cohort_avg_conversion": round(conv_sum / denom, 1),
        "cohort_avg_feature_rating": round(feat_sum / denom, 2),
        "cohort_radar": cohort_radar,
        "recent_personas": list(reversed(persona_registry[-60:])),
    }


def explain_interview_answer(question: str, persona: Dict) -> List[Dict]:
    """Identify which persona rules fired for module5.generate_answer."""
    rules = []
    behavior = persona.get("behavior", DEFAULT_BEHAVIOR)
    rules.append(
        {
            "rule": f"Behavior: {behavior}",
            "effect": ANSWERS.get(behavior, ANSWERS["Convenience Focused"]),
        }
    )
    psych = persona.get("psychology", {})
    if psych.get("price_sensitivity") == "high":
        rules.append({"rule": "price_sensitivity = high", "effect": "Emphasized price sensitivity"})
    if psych.get("technology_adoption") == "high":
        rules.append({"rule": "technology_adoption = high", "effect": "Emphasized trying new tech"})
    if psych.get("brand_loyalty") == "high":
        rules.append({"rule": "brand_loyalty = high", "effect": "Emphasized trusted brands"})
    if "delivery" in question.lower():
        rules.append({"rule": "Keyword 'delivery' detected", "effect": "Added fast delivery emphasis"})
    return rules


def build_full_state() -> Dict:
    indexes = compute_persona_indexes(active_persona, active_feature_results)
    return {
        "active_persona": active_persona,
        "active_persona_id": active_persona_id,
        "active_indexes": indexes,
        "registry": build_registry_analytics(),
        "memory": memory_store.show_memory(),
        "experiments": list(reversed(load_experiments())),
        "metadata": {
            "occupations": OCCUPATIONS,
            "interests": INTERESTS,
            "budgets": BUDGETS,
            "levels": LEVELS,
            "features": PRODUCT_FEATURES,
            "occupation_to_behavior": OCCUPATION_TO_BEHAVIOR,
            "default_behavior": DEFAULT_BEHAVIOR,
            "suggested_questions": INTERVIEW_QUESTIONS
            + [
                "How do you feel about delivery speed and shipping fees?",
                "What makes you trust a new shopping platform?",
            ],
        },
    }


# Initialize application state
memory_store = UserMemory(str(BASE_DIR / "memory.json"))
persona_registry = load_registry()
next_persona_seq = (max((p.get("id", 0) for p in persona_registry), default=0) + 1)

if persona_registry:
    last_entry = persona_registry[-1]
    active_persona = {
        "name": last_entry["name"],
        "age": last_entry["age"],
        "occupation": last_entry["occupation"],
        "interests": last_entry["interests"],
        "budget": last_entry["budget"],
        "behavior": last_entry["behavior"],
        "psychology": last_entry["psychology"],
    }
    active_persona_id = last_entry["id"]
    active_feature_results = test_features(active_persona)
else:
    active_persona = build_full_persona()
    active_feature_results = test_features(active_persona)
    init_idx = compute_persona_indexes(active_persona, active_feature_results)
    created = register_persona(active_persona, source="random", indexes=init_idx, persist=True)
    active_persona_id = created["id"]


@app.get("/")
def serve_index():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/state")
def get_state():
    with state_lock:
        return build_full_state()


@app.post("/api/persona/random")
def create_random_persona():
    global active_persona, active_persona_id, active_feature_results
    with state_lock:
        active_persona = build_full_persona()
        active_feature_results = test_features(active_persona)
        indexes = compute_persona_indexes(active_persona, active_feature_results)
        entry = register_persona(active_persona, source="random", indexes=indexes, persist=True)
        active_persona_id = entry["id"]
        return build_full_state()


@app.post("/api/persona/custom")
def create_custom(req: CustomPersonaRequest):
    global active_persona, active_persona_id, active_feature_results
    with state_lock:
        occ = req.occupation if req.occupation in OCCUPATIONS else OCCUPATIONS[0]
        intr = req.interests if req.interests in INTERESTS else INTERESTS[0]
        bud = req.budget if req.budget in BUDGETS else "medium"
        base = {
            "name": req.name.strip() or "Custom_User",
            "age": req.age,
            "occupation": occ,
            "interests": intr,
            "budget": bud,
        }
        persona = build_full_persona(base)
        if req.psychology:
            for k in ["risk_taking", "price_sensitivity", "brand_loyalty", "technology_adoption"]:
                val = req.psychology.get(k)
                if val in LEVELS:
                    persona["psychology"][k] = val
        active_persona = persona
        active_feature_results = test_features(active_persona)
        indexes = compute_persona_indexes(active_persona, active_feature_results)
        entry = register_persona(active_persona, source="custom", indexes=indexes, persist=True)
        active_persona_id = entry["id"]
        return build_full_state()


@app.post("/api/persona/preview")
def preview_persona(req: PreviewPersonaRequest):
    """Live preview without mutating saved state — updates behavior & journey graph as user edits inputs."""
    occ = req.occupation if req.occupation in OCCUPATIONS else OCCUPATIONS[0]
    intr = req.interests if req.interests in INTERESTS else INTERESTS[0]
    bud = req.budget if req.budget in BUDGETS else "medium"
    persona = {
        "name": req.name.strip() or "Preview_User",
        "age": req.age,
        "occupation": occ,
        "interests": intr,
        "budget": bud,
    }
    persona = generate_behavior(persona)
    psych = {
        "risk_taking": "medium",
        "price_sensitivity": "medium",
        "brand_loyalty": "medium",
        "technology_adoption": "medium",
    }
    if req.psychology:
        for k in psych:
            if req.psychology.get(k) in LEVELS:
                psych[k] = req.psychology[k]
    persona["psychology"] = psych
    indexes = compute_persona_indexes(persona)
    return {"preview_persona": persona, "preview_indexes": indexes}


@app.post("/api/persona/batch")
def batch_generate(req: BatchPersonaRequest):
    global active_persona, active_persona_id, active_feature_results
    with state_lock:
        created_list = []
        for _ in range(req.count):
            p = build_full_persona()
            feats = test_features(p)
            idx = compute_persona_indexes(p, feats)
            entry = register_persona(p, source="batch", indexes=idx, persist=False)
            created_list.append((p, feats, entry))
        save_registry(persona_registry)

        last_p, last_f, last_e = created_list[-1]
        active_persona = last_p
        active_feature_results = last_f
        active_persona_id = last_e["id"]
        return {
            "generated_count": req.count,
            "state": build_full_state(),
        }


@app.post("/api/persona/select/{persona_id}")
def select_persona(persona_id: int):
    global active_persona, active_persona_id, active_feature_results
    with state_lock:
        match = next((p for p in persona_registry if p["id"] == persona_id), None)
        if not match:
            raise HTTPException(status_code=404, detail="Persona ID not found")
        active_persona = {
            "name": match["name"],
            "age": match["age"],
            "occupation": match["occupation"],
            "interests": match["interests"],
            "budget": match["budget"],
            "behavior": match["behavior"],
            "psychology": match["psychology"],
        }
        active_persona_id = match["id"]
        active_feature_results = test_features(active_persona)
        return build_full_state()


@app.post("/api/interview")
def ask_interview(req: InterviewRequest):
    with state_lock:
        q = req.question.strip()
        if not q:
            raise HTTPException(status_code=400, detail="Question cannot be empty")
        ans = generate_answer(q, active_persona)
        memory_store.add_memory(q, ans)
        rules = explain_interview_answer(q, active_persona)
        return {
            "question": q,
            "answer": ans,
            "persona_name": active_persona["name"],
            "triggered_rules": rules,
            "memory": memory_store.show_memory(),
        }


@app.get("/api/memory")
def get_memory(q: str = ""):
    with state_lock:
        items = memory_store.search_memory(q) if q.strip() else memory_store.show_memory()
        return {"items": items, "total": len(memory_store.show_memory())}


@app.delete("/api/memory")
def clear_memory():
    with state_lock:
        memory_store.clear()
        return {"items": [], "total": 0}


@app.post("/api/features/test")
def run_feature_test():
    global active_feature_results
    with state_lock:
        active_feature_results = test_features(active_persona)
        return {
            "feature_ratings": active_feature_results,
            "indexes": compute_persona_indexes(active_persona, active_feature_results),
        }


@app.post("/api/features/dashboard")
def run_feature_dashboard(req: CountRequest):
    with state_lock:
        feedback_rows = []
        for i in range(1, req.count + 1):
            user = build_full_persona()
            feats = test_features(user)
            idx = compute_persona_indexes(user, feats)
            register_persona(user, source="dashboard", indexes=idx, persist=False)
            for item in feats:
                feedback_rows.append(
                    {
                        "user": f"User {i}",
                        "occupation": user["occupation"],
                        "budget": user["budget"],
                        "behavior": user["behavior"],
                        "feature": item["feature"],
                        "rating": item["rating"],
                    }
                )
        save_registry(persona_registry)

        df = pd.DataFrame(feedback_rows)
        summary = summarize_features(df)
        top_feature = summary.index[0]
        problems = count_problems(df)
        improvements = suggest_improvements(summary)

        summary_list = []
        by_feature_behavior = {}
        for feat, row in summary.iterrows():
            summary_list.append(
                {
                    "feature": feat,
                    "avg_rating": float(row["avg_rating"]),
                    "responses": int(row["responses"]),
                    "insight": row["insight"],
                    "problem_count": int(problems.get(feat, 0)),
                }
            )
            grp = best_group_for_feature(df, feat)
            by_feature_behavior[feat] = {str(k): float(v) for k, v in grp.items()}

        return {
            "count": req.count,
            "top_feature": top_feature,
            "summary": summary_list,
            "by_behavior": by_feature_behavior,
            "improvements": improvements,
            "low_rating_threshold": LOW_RATING,
            "registry": build_registry_analytics(),
        }


@app.post("/api/journey/single")
def simulate_single_journey():
    with state_lock:
        result = run_journey(active_persona)
        visited = []
        enriched_log = []
        for entry in result["log"]:
            visited.append(entry["step"])
            dc = drop_chance(entry["step"], active_persona, visited)
            enriched_log.append(
                {
                    "step": entry["step"],
                    "seconds": entry["seconds"],
                    "status": entry["status"],
                    "drop_chance_pct": round(dc * 100, 1),
                }
            )
        result["log"] = enriched_log
        return {
            "persona": active_persona,
            "result": result,
        }


@app.post("/api/journey/funnel")
def simulate_funnel(req: CountRequest):
    with state_lock:
        reached = {}
        dropped = {}
        by_behavior = {}
        completed_times = []

        for _ in range(req.count):
            p = build_full_persona()
            res = run_journey(p)
            idx = compute_persona_indexes(p)
            register_persona(p, source="funnel", indexes=idx, persist=False)

            for entry in res["log"]:
                reached[entry["step"]] = reached.get(entry["step"], 0) + 1
            if res["dropped_at"]:
                dropped[res["dropped_at"]] = dropped.get(res["dropped_at"], 0) + 1

            stats = by_behavior.setdefault(p["behavior"], [0, 0])
            stats[1] += 1
            if res["completed"]:
                stats[0] += 1
                completed_times.append(res["total_seconds"])

        save_registry(persona_registry)
        done = sum(s[0] for s in by_behavior.values())
        avg_time = round(sum(completed_times) / len(completed_times), 1) if completed_times else 0.0

        ordered_steps = [
            "Open Application",
            "Search Product",
            "Check Discounts",
            "Read Product Specs",
            "Compare Prices",
            "Read Reviews",
            "View Premium Options",
            "Add to Cart",
            "Checkout",
            "Use Saved Address",
            "Payment",
        ]
        step_funnel = []
        for s in ordered_steps:
            if s in reached or s in dropped:
                step_funnel.append(
                    {
                        "step": s,
                        "reached": reached.get(s, 0),
                        "dropped": dropped.get(s, 0),
                    }
                )

        behavior_rates = [
            {
                "behavior": beh,
                "completed": ok,
                "total": tot,
                "rate_pct": round((ok / tot) * 100, 1) if tot else 0.0,
            }
            for beh, (ok, tot) in sorted(by_behavior.items())
        ]

        return {
            "total": req.count,
            "completed": done,
            "completion_rate_pct": round((done / req.count) * 100, 1),
            "avg_time_seconds": avg_time,
            "step_funnel": step_funnel,
            "dropped_sorted": [
                {"step": k, "dropped": v}
                for k, v in sorted(dropped.items(), key=lambda x: -x[1])
            ],
            "by_behavior": behavior_rates,
            "registry": build_registry_analytics(),
        }


@app.post("/api/orchestrator/single")
def run_single_orchestrator():
    with state_lock:
        result = main_orchestrator(dict(active_persona))
        return {
            "result": result,
            "indexes": compute_persona_indexes(result["persona"], result["testing"]),
        }


@app.post("/api/orchestrator/panel")
def run_orchestrator_panel(req: CountRequest):
    with state_lock:
        feature_totals: Dict[str, List[int]] = {}
        drops: Dict[str, int] = {}
        advice: Dict[str, int] = {}
        completed = 0
        sample_traces = []

        for i in range(req.count):
            res = main_orchestrator()
            p = res["persona"]
            idx = compute_persona_indexes(p, res["testing"])
            register_persona(p, source="panel", indexes=idx, persist=False)

            for item in res["testing"]:
                feature_totals.setdefault(item["feature"], []).append(item["rating"])
            if res["journey"]["completed"]:
                completed += 1
            else:
                step = res["journey"]["dropped_at"]
                drops[step] = drops.get(step, 0) + 1
            for tip in res["analytics"]["recommendations"]:
                advice[tip] = advice.get(tip, 0) + 1
            if i < 5:
                sample_traces.append(
                    {
                        "name": p["name"],
                        "behavior": p["behavior"],
                        "completed": res["journey"]["completed"],
                        "dropped_at": res["journey"]["dropped_at"],
                        "avg_rating": res["analytics"]["average_rating"],
                        "trace": res["trace"],
                    }
                )

        save_registry(persona_registry)
        avg_features = [
            {
                "feature": feat,
                "avg_rating": round(sum(vals) / len(vals), 2),
            }
            for feat, vals in sorted(
                feature_totals.items(), key=lambda x: -sum(x[1]) / len(x[1])
            )
        ]
        top_recommendations = [
            {"recommendation": tip, "count": cnt}
            for tip, cnt in sorted(advice.items(), key=lambda x: -x[1])[:5]
        ]

        return {
            "total": req.count,
            "completed": completed,
            "completion_rate_pct": round((completed / req.count) * 100, 1),
            "avg_features": avg_features,
            "drops": [
                {"step": k, "count": v}
                for k, v in sorted(drops.items(), key=lambda x: -x[1])
            ],
            "top_recommendations": top_recommendations,
            "sample_traces": sample_traces,
            "registry": build_registry_analytics(),
        }


@app.get("/api/experiments")
def list_all_experiments():
    with state_lock:
        return {"experiments": list(reversed(load_experiments()))}


@app.post("/api/experiments")
def create_new_experiment(req: ExperimentRequest):
    with state_lock:
        product = req.product.strip() or "Online Shopping App"
        exp = create_experiment(product, req.number_of_users)
        save_report(exp)
        # Also reflect simulated experiment cohort in registry
        for _ in range(req.number_of_users):
            p = build_full_persona()
            idx = compute_persona_indexes(p)
            register_persona(p, source="experiment", indexes=idx, persist=False)
        save_registry(persona_registry)
        return {
            "experiment": exp,
            "report_text": build_report(exp),
            "experiments": list(reversed(load_experiments())),
            "registry": build_registry_analytics(),
        }


@app.get("/api/experiments/{exp_id}/report")
def get_experiment_report(exp_id: int):
    with state_lock:
        exp = get_experiment(exp_id)
        if not exp:
            raise HTTPException(status_code=404, detail="Experiment not found")
        return {
            "experiment": exp,
            "report_text": build_report(exp),
        }


@app.post("/api/registry/reset")
def reset_registry():
    global persona_registry, next_persona_seq, active_persona, active_persona_id, active_feature_results
    with state_lock:
        persona_registry = []
        next_persona_seq = 1
        active_persona = build_full_persona()
        active_feature_results = test_features(active_persona)
        init_idx = compute_persona_indexes(active_persona, active_feature_results)
        created = register_persona(active_persona, source="random", indexes=init_idx, persist=True)
        active_persona_id = created["id"]
        return build_full_state()


app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
