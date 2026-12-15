
import os
from datetime import datetime
from io import BytesIO
from xml.sax.saxutils import escape

import matplotlib
matplotlib.use("Agg")                    
import matplotlib.pyplot as plt
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

from module5 import build_full_persona
from module6 import test_features
from module7 import run_journey
from module9 import (LOW_RATING, best_group_for_feature, count_problems,
                     suggest_improvements, summarize_features)


def register_fonts():
    """Use the DejaVu font that ships with matplotlib, so the arrow (→) prints correctly."""
    font_dir = os.path.join(matplotlib.get_data_path(), "fonts", "ttf")
    try:
        pdfmetrics.registerFont(TTFont("Report", os.path.join(font_dir, "DejaVuSans.ttf")))
        pdfmetrics.registerFont(TTFont("Report-Bold", os.path.join(font_dir, "DejaVuSans-Bold.ttf")))
        pdfmetrics.registerFontFamily("Report", normal="Report", bold="Report-Bold",
                                      italic="Report", boldItalic="Report-Bold")
        return "Report", "Report-Bold", " → "
    except Exception:
        return "Helvetica", "Helvetica-Bold", " -> "     # safe fallback


BODY_FONT, BOLD_FONT, ARROW = register_fonts()


def build_styles():
    styles = getSampleStyleSheet()
    styles["Normal"].fontName = BODY_FONT
    styles["Normal"].fontSize = 10
    styles["Normal"].leading = 15
    styles["Title"].fontName = BOLD_FONT
    styles["Title"].textColor = colors.navy
    styles["Title"].fontSize = 19
    styles["Title"].leading = 24
    styles["Heading2"].fontName = BOLD_FONT
    styles["Heading2"].textColor = colors.navy
    styles.add(ParagraphStyle("Small", parent=styles["Normal"], fontSize=8.5,
                              textColor=colors.grey, leading=12))
    return styles



def run_panel_data(num_users, num_journeys):
    """Build one panel of synthetic users. Returns everything the report needs."""
    rows, people, reached, dropped = [], [], {}, {}
    journeys = []

    for number in range(1, num_users + 1):
        user = build_full_persona()
        ratings = test_features(user)
        trip = run_journey(user)

        for item in ratings:
            rows.append({
                'user': f"User {number}",
                'occupation': user['occupation'],
                'budget': user['budget'],
                'behavior': user['behavior'],
                'feature': item['feature'],
                'rating': item['rating'],
            })
        people.append({'behavior': user['behavior'], 'budget': user['budget'],
                       'completed': trip['completed'], 'seconds': trip['total_seconds']})

        for entry in trip['log']:
            reached[entry['step']] = reached.get(entry['step'], 0) + 1
        if trip['dropped_at']:
            dropped[trip['dropped_at']] = dropped.get(trip['dropped_at'], 0) + 1

        if len(journeys) < num_journeys:
            journeys.append({
                'user': f"{user['name']} ({user['behavior']}, {user['budget']} budget)",
                'journey': [e['step'] for e in trip['log']],
                'completed': trip['completed'],
                'dropped_at': trip['dropped_at'],
                'seconds': trip['total_seconds'],
            })

    return {
        'df': pd.DataFrame(rows),
        'people': pd.DataFrame(people),
        'dropped': dropped,
        'journeys': journeys,
    }



def chart_to_image(width_inch, height_inch):
    """Save the current matplotlib figure into memory and return a reportlab Image."""
    plt.tight_layout()
    chart_buffer = BytesIO()
    plt.savefig(chart_buffer, format="png", dpi=150)
    plt.close()
    chart_buffer.seek(0)
    return Image(chart_buffer, width=width_inch * inch, height=height_inch * inch)


def feature_chart(summary):
    plt.figure(figsize=(7, 4))
    bars = plt.bar(summary.index, summary['avg_rating'],
                   color=["#1f3a8a" if v >= 4 else "#d97706" if v >= 3 else "#b91c1c"
                          for v in summary['avg_rating']])
    for bar, value in zip(bars, summary['avg_rating']):
        plt.text(bar.get_x() + bar.get_width() / 2, value + 0.08, f"{value:.2f}", ha="center")
    plt.title("Average Feature Ratings")
    plt.xlabel("Features")
    plt.ylabel("Average Rating")
    plt.ylim(0, 5)
    return chart_to_image(4.9, 2.2)


def dropoff_chart(dropped):
    ordered = sorted(dropped.items(), key=lambda item: item[1])
    plt.figure(figsize=(7, 3.5))
    plt.barh([step for step, _ in ordered], [count for _, count in ordered], color="#b91c1c")
    plt.title("Where Customers Left the App")
    plt.xlabel("Number of customers")
    return chart_to_image(5.4, 2.7)



def styled_table(data, col_widths):
    """Navy header row, grey grid, light stripes - same style as the notebook."""
    table = Table(data, colWidths=col_widths, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.navy),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), BOLD_FONT),
        ("FONTNAME", (0, 1), (-1, -1), BODY_FONT),
        ("FONTSIZE", (0, 0), (-1, -1), 9.5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.whitesmoke]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    return table


def add_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont(BODY_FONT, 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(0.75 * inch, 0.5 * inch, "Synthetic Survey Engine v2 - Research Report")
    canvas.drawRightString(A4[0] - 0.75 * inch, 0.5 * inch, f"Page {doc.page}")
    canvas.restoreState()



def generate_pdf_report(num_users=50, num_journeys=3, product="Online Shopping App"):
    """Run a panel and return the finished PDF as bytes."""
    data = run_panel_data(num_users, num_journeys)
    df, people = data['df'], data['people']
    summary = summarize_features(df)
    problems = count_problems(df)
    improvements = suggest_improvements(summary)

    done = int(people['completed'].sum())
    completion_rate = done / num_users * 100
    avg_time = people[people['completed']]['seconds'].mean()

    buffer = BytesIO()
    pdf = SimpleDocTemplate(buffer, pagesize=A4, title="Synthetic Survey Engine Report",
                            leftMargin=0.75 * inch, rightMargin=0.75 * inch,
                            topMargin=0.75 * inch, bottomMargin=0.9 * inch)
    styles = build_styles()
    content = []

    # Title block
    content.append(Paragraph("Synthetic Survey Engine - Product Research Report", styles["Title"]))
    content.append(Paragraph(
        f"Product: {escape(product)} &nbsp;|&nbsp; Synthetic users: {num_users} &nbsp;|&nbsp; "
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles["Small"]))
    content.append(Spacer(1, 14))

    # 1. Objective
    content.append(Paragraph("1. Objective", styles["Heading2"]))
    content.append(Paragraph(
        f"This report tests the {escape(product)} on {num_users} virtual customers instead of real ones. "
        "It shows which features customers like, where they leave the app, and what to improve "
        "before launch.", styles["Normal"]))
    content.append(Spacer(1, 10))

    # 2. Method
    content.append(Paragraph("2. Method", styles["Heading2"]))
    content.append(Paragraph(
        "Each synthetic user is given an age, occupation, interest, budget, behavior type and "
        "personality traits. Every user rates three features from 1 to 5 (free delivery, cash on "
        "delivery, AI recommendations) and then walks through a simulated shopping journey from "
        "opening the app to payment. At each step the user has a chance of leaving, which depends "
        "on their personality.", styles["Normal"]))
    content.append(Spacer(1, 10))

    # 3. Participant summary
    content.append(Paragraph("3. Participant Summary", styles["Heading2"]))
    by_behavior = people['behavior'].value_counts()
    table_data = [["Customer Type", "Users", "Share"]]
    for behavior, count in by_behavior.items():
        table_data.append([behavior, str(count), f"{count / num_users * 100:.0f}%"])
    content.append(styled_table(table_data, [3 * inch, 1.2 * inch, 1.2 * inch]))
    budget_text = ", ".join(f"{b}: {c}" for b, c in people['budget'].value_counts().items())
    content.append(Spacer(1, 6))
    content.append(Paragraph(f"Budget mix - {budget_text}", styles["Small"]))
    content.append(Spacer(1, 10))

    # 4. Feature results
    content.append(Paragraph("4. Feature Results", styles["Heading2"]))
    feature_data = [["Feature", "Average Rating", "Responses", "Insight"]]
    for feature, row in summary.iterrows():
        feature_data.append([feature, f"{round(row['avg_rating'], 2)}", str(int(row['responses'])),
                             row['insight']])
    content.append(styled_table(feature_data, [1.9 * inch, 1.4 * inch, 1.1 * inch, 1.9 * inch]))
    content.append(Spacer(1, 8))
    content.append(feature_chart(summary))
    content.append(Spacer(1, 10))

    # 5. Key insights
    content.append(Paragraph("5. Key Insights", styles["Heading2"]))
    best_feature = summary['avg_rating'].idxmax()
    weakest_feature = summary['avg_rating'].idxmin()
    best_group = best_group_for_feature(df, best_feature)
    insights = [
        f"Highest rated feature: <b>{best_feature}</b>",
        f"Average rating: {summary['avg_rating'].max():.2f} / 5",
        f"Lowest rated feature: <b>{weakest_feature}</b> ({summary['avg_rating'].min():.2f} / 5)",
        f"Group that liked '{best_feature}' most: <b>{best_group.index[0]}</b> "
        f"({best_group.iloc[0]:.2f} / 5)",
        f"Customers who completed a purchase: <b>{done} of {num_users} ({completion_rate:.0f}%)</b>",
    ]
    if done:
        insights.append(f"Average time to buy: {avg_time:.0f} seconds")
    if data['dropped']:
        top_step = max(data['dropped'], key=data['dropped'].get)
        insights.append(f"Most customers left at: <b>{top_step}</b> "
                        f"({data['dropped'][top_step]} users)")
    low_total = int(problems.sum()) if not problems.empty else 0
    insights.append(f"Low ratings ({LOW_RATING} or below): {low_total} out of {len(df)} ratings")
    for line in insights:
        content.append(Paragraph("• " + line, styles["Normal"]))
    content.append(Spacer(1, 6))
    content.append(Paragraph("<b>Suggested improvements</b>", styles["Normal"]))
    for tip in improvements:
        content.append(Paragraph("• " + escape(tip), styles["Normal"]))
    content.append(Spacer(1, 15))

    # 6. Simulated user journeys
    journey_heading = [Paragraph("6. Simulated User Journeys", styles["Heading2"])]
    if data['dropped']:
        journey_heading += [dropoff_chart(data['dropped']), Spacer(1, 8)]
    content.append(KeepTogether(journey_heading))
    for journey in data['journeys']:
        if journey['completed']:
            outcome = f"Purchase completed in {journey['seconds']} seconds."
        else:
            outcome = f"Left at '{journey['dropped_at']}' after {journey['seconds']} seconds."
        content.append(KeepTogether([
            Paragraph(f"<b>{escape(journey['user'])}</b>", styles["Normal"]),
            Paragraph(ARROW.join(journey['journey']), styles["Normal"]),
            Paragraph(outcome, styles["Small"]),
            Spacer(1, 8),
        ]))

    # 7. Conclusion
    content.append(Paragraph("7. Conclusion", styles["Heading2"]))
    content.append(Paragraph(
        "This report summarizes simulated feedback "
        "generated by synthetic users. The results can "
        "support early-stage product exploration. "
        "They should not be treated as actual customer "
        "feedback or a replacement for real-user research.",
        styles["Normal"]))

    # Build PDF
    pdf.build(content, onFirstPage=add_page_number, onLaterPages=add_page_number)
    buffer.seek(0)
    return buffer.getvalue()


def save_pdf_report(filename=None, num_users=50, num_journeys=3, product="Online Shopping App"):
   
    if filename is None:
        filename = f"survey_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    with open(filename, "wb") as f:
        f.write(generate_pdf_report(num_users, num_journeys, product))
    print(f"PDF report saved as {filename}")
    return filename


if __name__ == "__main__":
    save_pdf_report("survey_report.pdf")