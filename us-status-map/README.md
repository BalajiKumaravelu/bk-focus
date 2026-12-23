# US status map

Draws a US tile map (50 states + DC) with each state colored by status. Useful for showing progress on anything done state by state, like registrations or licenses.

## Run it

```bash
pip install pillow
python make_map.py sample_status.csv --title "State Registrations" --out map.png
```

## Input

A CSV with two columns, `state` (two-letter code) and `status`:

| status | Color | Legend |
|---|---|---|
| `active` | green | Registered / Active |
| `submitted` | blue | Awaiting approval / confirmation |
| `blocked` | orange | Blocked |
| `in_progress` | gray | In progress / challenges |
| anything else, or missing | light gray | Not started |

`sample_status.csv` is made-up data for trying it out.

## Notes

- Uses the DejaVu fonts that ship with most Linux systems. On another system, change `BOLD` and `REGULAR` in the script to font files you have.
- Keep real status files out of this repo.
