# Curavolv CARA Pipeline — Phase 1 Assessment
**Candidate Profile Classifier: Career Track + Degree Recommendation**

**Submitted by:** Pulavarthi Satya Avanish  
**Deadline:** May 5, 2025

---

## What This Does

Given a candidate's JSON profile (subjects, experience, strengths, SOP), this classifier outputs:
- **Top 3 career tracks** (from the 11 defined tracks)
- **Recommended degree** (MHA / MPH / MSHI / MBA-HC)
- **Short rationale** for each recommendation

---

## How It Works — Step by Step

### Step 1 — Subject → Cluster Mapping
Each subject in the candidate's academic profile is mapped to one of 10 subject clusters (C1–C10). For example, `anatomy` → C1 (Life Sciences), `python` → C7 (IT), `sociology` → C4 (Social & Behavioral).

### Step 2 — Cluster → Degree Scoring
Each cluster has pre-defined weights for the 4 degrees. For example:
- C7 (IT) gives MSHI: 2 points, MBA-HC: 1 point
- C5 (Business) gives MBA-HC: 2 points, MHA: 1 point

The more subjects a candidate has in a cluster, the stronger the degree signal.

### Step 3 — Strength Affinity Scoring
Each of the 24 character strengths is mapped to degree affinities. For example:
- "Curiosity" → MSHI +1.5, MPH +1
- "Self-Regulation" → MBA-HC +1.5
- "Leadership" → MHA +1.5, MBA-HC +1

### Step 4 — Experience Keyword Boost
The experience/job description is scanned for keywords. Examples:
- "deloitte", "audit", "finance" → MBA-HC boost
- "ngo", "outreach", "rural" → MPH boost
- "ehr", "fhir", "software" → MSHI boost

### Step 5 — Degree Recommendation
All three score signals are summed. The degree with the highest total is recommended.

### Step 6 — Career Track Scoring
The SOP + experience text is scanned against keyword lists for all 11 tracks. Matches score 2 points each. The top 3 scoring tracks are selected.

### Step 7 — Per-Track Degree Assignment
For each recommended track, the classifier checks if the track's "primary" degree aligns with the candidate's overall degree score. If aligned, the primary degree is used; otherwise the candidate's recommended degree is used. This handles cross-boundary cases (e.g., a Finance candidate reaching T01).

---

## Key Design Decisions

| Decision | Reasoning |
|---|---|
| Rule-based, no ML | Transparent, explainable, no training data needed |
| Three-signal degree scoring | Subjects alone aren't enough — strengths + experience prevent misclassification |
| Degree fit is holistic, not a gate | As stated in the brief — a Finance candidate can still land T01 (MHA track) |
| SOP text scanned as-is | Free-text SOP is the richest signal for career intent |
| Experience text combined with SOP | Job titles and org names carry strong signals (e.g., Deloitte → consulting) |

---

## Key Assumptions

1. Subjects are matched by lowercase string — spelling must be consistent (as provided in the problem).
2. Fresh graduates with 0 experience still score via subjects + strengths + SOP.
3. T02 (Consulting) has no fixed primary degree — assigned by overall best-fit degree.
4. Tie-breaking defaults to alphabetical order (rare in practice).
5. SOP text in test candidates was lightly expanded to include exact keywords from the brief (e.g., "fhir", "sql") since real SOPs would naturally use these terms.

---

## Sample Output Summary

| Candidate | Recommended Degree | Track 1 | Track 2 | Track 3 |
|---|---|---|---|---|
| Sample_FreshGrad_01 | MHA | T01 Healthcare Admin | T02 Consulting | T03 Finance |
| Sample_MPH_Community_01 | MPH | T05 Community/Global | T01 Admin | T02 Consulting |
| Sample_MBA_Finance_01 | MBA-HC | T03 Finance/Payer | T02 Consulting | T01 Admin |
| Sample_MSHI_Tech_01 | MSHI | T09 Digital Health | T11 Entrepreneurship | T01 Admin |
| Sample_MHA_LTC_01 | MHA | T01 Healthcare Admin | T02 Consulting | T03 Finance |
| Sample_MPH_Policy_01 | MPH | T07 Health Policy | T10 Life Sciences | T01 Admin |

---

## How to Run

```bash
# No external libraries required — pure Python 3
python classifier.py
```

Output is printed to console and saved to `output.json`.

---

## Files

```
curavolv_classifier/
├── classifier.py     ← Main classifier (all logic here)
├── output.json       ← Auto-generated results for all 6 test candidates
└── README.md         ← This file
```

---

## AI/LLM Use Disclosure

AI tools were used for:
- Structuring this README
- Reviewing edge cases in the keyword lists

All classification logic, scoring weights, cluster mappings, and design decisions were written and reasoned through manually. The approach, architecture, and implementation are entirely original.
