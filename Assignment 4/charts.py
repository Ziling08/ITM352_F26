#Create result charts from the saved daily records.
import base64
import io
import logging
from threading import Lock

# Only draw one Matplotlib figure at a time.
CHART_LOCK = Lock()

CHARTS = [
    ("gpa", "GPA", "#5c76be", 4),
    ("money", "Cash ($)", "#e8b357", None),
    ("energy", "Energy", "#72c777", 100),
    ("happiness", "Happiness", "#d26285", 100)
]


def chart_values(game, stat):
    # Start with Day 0 and add each day's saved value.
    days = [0]
    values = [game["starting_stats"][stat]]
    for record in game["daily_records"]:
        days.append(record["day"])
        values.append(record[stat])
    return days, values


def make_chart(game):
    import matplotlib
    matplotlib.use("Agg")  # Draw charts without opening a window.
    import matplotlib.pyplot as plt

    with CHART_LOCK:
        plt.figure(figsize=(10, 7))
        try:
            # Make one line chart for each of the four stats.
            for number, (stat, title, color, limit) in enumerate(CHARTS, 1):
                days, values = chart_values(game, stat)
                plt.subplot(2, 2, number)
                plt.plot(days, values, marker="o", color=color)
                plt.title(title)
                plt.xlabel("Day (0 = start)")
                plt.xlim(0, 14)
                plt.xticks(range(0, 15, 2))
                if limit is None:
                    limit = max(1, max(values) * 1.1)
                plt.ylim(0, limit)
                plt.grid(alpha=0.25)

            plt.tight_layout()
            # Keep the PNG in memory so Flask can show it on the results page.
            output = io.BytesIO()
            plt.savefig(output, format="png")
            return output.getvalue()
        finally:
            plt.close()

# AI assistance: ChatGPT helped add a backup SVG chart when Matplotlib fails.
def make_backup_chart(game):
    # SVG uses only Python strings, so no extra library is needed.
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 660" font-family="Arial, sans-serif" fill="#263e35">',
             '<rect width="1000" height="660" fill="#fffefb"/>']
    for i, (stat, title, color, limit) in enumerate(CHARTS):
        days, values = chart_values(game, stat)
        maximum = limit or max(1, max(values) * 1.12)
        x = 70 + (i % 2) * 490
        y = 54 + (i // 2) * 320
        w, h = 390, 220
        parts.append(f'<text x="{x}" y="{y-18}" font-size="21" font-weight="bold">{title}</text>')
        for tick in range(5):
            yy = y + h - h * tick / 4
            label = f"{maximum*tick/4:.1f}" if stat == "gpa" else f"{maximum*tick/4:.0f}"
            parts.append(f'<line x1="{x}" x2="{x+w}" y1="{yy}" y2="{yy}" stroke="#dfe3d7"/><text x="{x-8}" y="{yy+5}" text-anchor="end" font-size="14">{label}</text>')
        points = []
        for day, value in zip(days, values):
            xx, yy = x+w*day/14, y+h-h*value/maximum
            points.append(f"{xx:.1f},{yy:.1f}")
        parts.append(f'<polyline points="{" ".join(points)}" fill="none" stroke="{color}" stroke-width="3"/>')
        for point in points:
            xx, yy = point.split(",")
            parts.append(f'<circle cx="{xx}" cy="{yy}" r="4" fill="{color}"/>')
        for day in range(0,15,2):
            parts.append(f'<text x="{x+w*day/14}" y="{y+h+22}" text-anchor="middle" font-size="14">{day}</text>')
        parts.append(f'<text x="{x+w/2}" y="{y+h+43}" text-anchor="middle" font-size="14">Day (0 = start)</text>')
    parts.append('</svg>')
    return ''.join(parts).encode('utf-8')


def chart_image(game):
    try:
        return make_chart(game), "image/png"
    except Exception:
        logging.exception("Matplotlib could not render; using the backup SVG chart.")
        return make_backup_chart(game), "image/svg+xml"


def chart_data_uri(game):
    content, mime = chart_image(game)
    encoded = base64.b64encode(content).decode("ascii")
    return f"data:{mime};base64,{encoded}"