"""Draw a US tile map (50 states + DC) colored by status.

Usage:
    python make_map.py sample_status.csv --title "State Registrations" --out map.png

The CSV needs two columns: state (two-letter code) and status.
Status values: active, submitted, blocked, in_progress. Anything else,
or a state missing from the CSV, is drawn as "not started".
"""
import argparse
import csv
import datetime

from PIL import Image, ImageDraw, ImageFont

# (row, column, state) positions for a tile-grid map of the US.
GRID = [
    (0, 11, 'ME'),
    (1, 0, 'WA'), (1, 1, 'ID'), (1, 2, 'MT'), (1, 3, 'ND'), (1, 4, 'MN'), (1, 5, 'WI'),
    (1, 6, 'MI'), (1, 9, 'NY'), (1, 10, 'VT'), (1, 11, 'NH'),
    (2, 0, 'OR'), (2, 1, 'NV'), (2, 2, 'WY'), (2, 3, 'SD'), (2, 4, 'IA'), (2, 5, 'IL'),
    (2, 6, 'IN'), (2, 7, 'OH'), (2, 8, 'PA'), (2, 9, 'NJ'), (2, 10, 'MA'), (2, 11, 'RI'),
    (3, 0, 'CA'), (3, 1, 'UT'), (3, 2, 'CO'), (3, 3, 'NE'), (3, 4, 'MO'), (3, 5, 'KY'),
    (3, 6, 'WV'), (3, 7, 'VA'), (3, 8, 'MD'), (3, 9, 'DE'), (3, 10, 'CT'),
    (4, 1, 'AZ'), (4, 2, 'NM'), (4, 3, 'KS'), (4, 4, 'AR'), (4, 5, 'TN'), (4, 6, 'NC'),
    (4, 7, 'SC'), (4, 8, 'DC'),
    (5, 3, 'OK'), (5, 4, 'LA'), (5, 5, 'MS'), (5, 6, 'AL'), (5, 7, 'GA'),
    (6, 0, 'AK'), (6, 1, 'HI'), (6, 3, 'TX'), (6, 8, 'FL'),
]

# status -> (color, legend label)
STATUSES = {
    'active': ('#21a052', 'Registered / Active'),
    'submitted': ('#2b6cb0', 'Awaiting approval / confirmation'),
    'blocked': ('#dd6b20', 'Blocked'),
    'in_progress': ('#a0aec0', 'In progress / challenges'),
    'not_started': ('#e2e8f0', 'Not started'),
}

BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
REGULAR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def load_status(path):
    status = {}
    with open(path, newline='') as f:
        for row in csv.DictReader(f):
            code = row['state'].strip().upper()
            value = row['status'].strip().lower().replace(' ', '_')
            status[code] = value if value in STATUSES else 'not_started'
    return status


def draw(status, title, subtitle, out, scale=2):
    s = scale
    img = Image.new('RGB', (1720 * s, 1300 * s), 'white')
    d = ImageDraw.Draw(img)
    f_title = ImageFont.truetype(BOLD, 40 * s)
    f_sub = ImageFont.truetype(REGULAR, 25 * s)
    f_tile = ImageFont.truetype(BOLD, 30 * s)

    d.text((40 * s, 28 * s), title, font=f_title, fill='#1a202c')
    d.text((40 * s, 92 * s), subtitle, font=f_sub, fill='#4a5568')

    counts = {k: 0 for k in STATUSES}
    step, size = 136 * s, 128 * s
    for r, c, code in GRID:
        key = status.get(code, 'not_started')
        counts[key] += 1
        color = STATUSES[key][0]
        x, y = 40 * s + c * step, 152 * s + r * step
        d.rounded_rectangle([x, y, x + size, y + size], radius=12 * s, fill=color)
        text_color = '#1a202c' if key == 'not_started' else 'white'
        d.text((x + size / 2, y + size / 2), code, font=f_tile, fill=text_color, anchor='mm')

    # Legend: only statuses that appear, two per row.
    shown = [k for k in STATUSES if counts[k]]
    for i, key in enumerate(shown):
        px, py = (40 if i % 2 == 0 else 896), 1130 + (i // 2) * 52
        d.rounded_rectangle([px * s, py * s, (px + 32) * s, (py + 32) * s], radius=4 * s,
                            fill=STATUSES[key][0])
        d.text(((px + 48) * s, (py + 16) * s), f'{STATUSES[key][1]} — {counts[key]}',
               font=f_sub, fill='#1a202c', anchor='lm')

    img.save(out)
    return counts


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('csv', help='CSV with columns: state,status')
    p.add_argument('--title', default='State Registrations')
    p.add_argument('--subtitle', default=None, help='defaults to "Status as of <today>"')
    p.add_argument('--out', default='us_status_map.png')
    a = p.parse_args()
    subtitle = a.subtitle or 'Status as of ' + datetime.date.today().strftime('%b %d, %Y')
    counts = draw(load_status(a.csv), a.title, subtitle, a.out)
    print(a.out, {k: v for k, v in counts.items() if v})


if __name__ == '__main__':
    main()
