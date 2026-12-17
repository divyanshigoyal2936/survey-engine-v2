# Synthetic Survey Engine v2

Test a shopping app on **virtual customers** instead of real ones. The engine creates
synthetic personas, interviews them, rates product features (free delivery, cash on delivery,
AI recommendations), simulates their shopping journey, and reports where customers leave.

## Features
- Persona generation with age, occupation, interest, budget, behavior type and personality traits
- Interview answers in the persona's voice, with memory
- Feature rating and analytics (best and weakest feature, suggestions)
- Customer journey and funnel simulation with a drop-off chance at every step
- Experiments saved with reports
- PDF research report (`module11.py`)
- Web dashboard (FastAPI) and a desktop window (Tkinter)

## Project files
| File | Purpose |
|---|---|
| `module1.py` to `module5.py` | Persona, behavior, memory, traits, interview answers |
| `module6.py` | Feature rating |
| `module7.py` | Journey and funnel simulation |
| `module8.py` | Orchestrator for the whole pipeline |
| `module9.py` | Analytics dashboard |
| `module10.py` | Experiments and reports |
| `module11.py` | PDF research report |
| `main.py` | Terminal menu |
| `ui.py` | Desktop interface (Tkinter) |
| `web_app.py` and `static/` | Web dashboard |

## Run it
```bash
git clone https://github.com/<your-username>/survey-engine-v2.git
cd survey-engine-v2
pip install -r requirements.txt
python main.py        # terminal menu
python ui.py          # desktop window
python web_app.py     # web dashboard at http://127.0.0.1:8000
python module11.py    # creates survey_report.pdf
```

## Tech stack
Python 3, FastAPI, Uvicorn, Pydantic, pandas, matplotlib, reportlab, Tkinter,
HTML, CSS and JavaScript, JSON files for storage.

## Note
The simulation is rule-based. Drop-off percentages and trait adjustments are assumptions,
not measurements from real shoppers.
