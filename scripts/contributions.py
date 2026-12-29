"""Convert the public profile calendar on stdin to the animated SVG on stdout."""
from datetime import date, timedelta
from html.parser import HTMLParser
from math import pi, sin
from pathlib import Path
from string import Template
import sys


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if tag == "td" and "data-date" in data and "data-level" in data:
            day = date.fromisoformat(data["data-date"])
            level = int(data["data-level"])
            if level not in range(5) or day in self.days:
                raise ValueError(f"Invalid calendar entry for {day}")
            self.days[day] = level


def render(html):
    parser = Calendar()
    parser.feed(html)
    parser.close()
    days = parser.days
    if not 365 <= len(days) <= 371 or (max(days) - min(days)).days + 1 != len(days):
        raise ValueError("Expected a complete year of public GitHub activity")

    # GitHub lays out each week Sunday first, with the newest week on the right.
    first = min(days) - timedelta(days=(min(days).weekday() + 1) % 7)
    columns = (max(days) - first).days // 7 + 1
    duration, offset = 12, -5.4
    start, travel = -184, 1568

    def height(t):
        return round(103 + 22 * sin(6 * pi * t))

    path = []
    for step in range(51):
        t = step / 50
        path.append(f"      {step * 2}% {{ transform: translate({start + travel*t:.1f}px,{height(t)}px) }}")

    grid, snacks = [], []
    for day, level in sorted(days.items()):
        week, weekday = divmod((day - first).days, 7)
        x = 600 + (week - (columns - 1) / 2) * 22
        y = 36 + weekday * 22
        grid.append(f'    <use href="#day" x="{x:g}" y="{y}"/>')
        if level:
            # Begin the pop just before the kitten's mouth reaches the column.
            t = (x - 8 - start) / travel
            delay = duration * (t - .029) + offset
            lift = height(t) + 5 - y
            snacks.append(
                f'    <g transform="translate({x:g} {y})"><use href="#day" class="snack l{level}" '
                f'style="--lift:{lift}px;animation-delay:{delay:.3f}s"/></g>'
            )

    template = Template(Path(__file__).with_name("chase.svg").read_text(encoding="utf-8"))
    return template.substitute(
        period=f"{min(days)} – {max(days)}",
        duration=duration, offset=offset,
        path="\n".join(path), grid="\n".join(grid), snacks="\n".join(snacks),
    )


if __name__ == "__main__":
    sys.stdout.write(render(sys.stdin.read()))
