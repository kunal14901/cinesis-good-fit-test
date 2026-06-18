# Cinesis Good Fit Test — Solution

## Part A — Driver Profile Extraction

Extracted from the raw phone-call transcript using rule-based reading of plain speech:

| Field | Value | Evidence |
|---|---|---|
| Current Location | Dallas, TX | "I'm in Dallas" |
| Home Base | San Antonio, TX | Dispatcher: "You're based in San Antonio?" → Driver: "Yes, that's correct." |
| Min Rate/Mile | $2.00 | "As long as it's above $2 per mile, I'll consider it." |
| Equipment | Hotshot / Gooseneck | "I run a hotshot gooseneck trailer." |
| Weight Capacity | ~20,000 lb (implied) | Hotshot gooseneck standard; never stated explicitly |

## Part B — Load Ranking

Formula: `effective_rate = price ÷ (deadhead_to_origin + loaded_miles + deadhead_home)`
All distances via **haversine** (straight-line miles).

### Top 3 Eligible Loads

| Rank | Load | Route | Price | Total Miles | Eff. Rate/Mile |
|------|------|-------|-------|-------------|----------------|
| 1 | L03 | Austin → Corpus Christi | $1,500 | 484.3 mi | $3.098 |
| 2 | L08 | Dallas → McAllen | $1,700 | 685.4 mi | $2.480 |
| 3 | L02 | Houston → Laredo | $1,600 | 661.7 mi | $2.418 |

### Incomplete rows
- **L06** (missing price) — skipped
- **L07** (missing destination) — skipped

### Notable rejected load
**L04** (Plano → Memphis, $1,500) — Van trailer + 38,000 lb weight; fails both equipment and weight filters. Highest-priced ineligible load — the trap.

## Usage

```bash
pip install openpyxl
python solution.py
```
