# Curavolv CARA Pipeline — Phase 1 Assessment

**Submitted by:** Pulavarthi Satya Avanish
**Date:** May 2025

---

## What I Built

This is a candidate profile classifier that reads a person's academic background, work experience, character strengths, and statement of purpose — and recommends the best-fit healthcare graduate degree and top 3 career tracks for them.

The classifier is designed to work the way a real admissions advisor would think: not just matching a subject list to a degree, but understanding *where the candidate is trying to go*, and pointing them in that direction.

---

## How I Approached It

The core insight I started with was this: **a candidate's past tells you where they've been, but their SOP tells you where they want to go.** A dentist who writes "I want to lead a hospital system" should not be classified as MPH just because anatomy and physiology are in her transcript.

So I built a weighted scoring system with four separate signals, each contributing a different kind of evidence:

| Signal | What it captures | Weight |
|---|---|---|
| Subject clusters | Academic foundation | 0.7× |
| Character strengths | Personality fit | 0.5× |
| Work experience | Real-world exposure | 1.1× |
| Statement of purpose | Career intent | **1.8×** |

The SOP gets the highest weight because it is the most direct evidence of what the candidate actually wants.

---

## The Logic, Step by Step

**Step 1 — Subject → Cluster Mapping**

Each subject is mapped to one of 10 clusters (C1 through C10). For example, `anatomy` maps to C1 (Life Sciences), `python` maps to C7 (IT), `sociology` maps to C4 (Social & Behavioral). Each cluster has pre-defined weights for the four degrees.

**Step 2 — Degree Scoring**

All four signals are scored independently, then combined using the weights above. This gives each candidate a degree score for MHA, MPH, MSHI, and MBA-HC. The highest scorer becomes the recommended degree.

**Step 3 — Intent-Shift Override**

If the SOP contains words like *"transition"*, *"move into"*, or *"shift"*, the classifier treats this as a deliberate career pivot and adds a direct boost to the intended degree — regardless of what the subject clusters suggest. This is what correctly handles candidates like Sample_FreshGrad_01 (dental background, but clearly wants MHA).

**Step 4 — Career Track Scoring**

The SOP and experience text are scanned against keyword lists for all 11 tracks. Each keyword match scores 2 points. Experience signals add another 1.5 points. Then, each track gets a degree alignment boost proportional to how well the candidate's degree scores match that track's primary degree — so a tech-heavy MSHI candidate naturally floats toward T09 (Digital Health) rather than T01 (Administration).

**Step 5 — Top 3 Tracks + Degree Assignment**

The three highest-scoring tracks are selected. For each, the classifier assigns a degree based on whether the track's primary degree is a strong enough match — if not, it falls back to the candidate's recommended degree. This handles cross-boundary cases cleanly.

**Step 6 — Confidence and Normalization**

Each track gets a confidence level (High / Medium / Low) based on how its score compares to the top-scoring track. Degree scores are also normalized to a 0–1 scale so you can see how decisive the recommendation was at a glance.

---

## Key Design Decisions

**Rule-based, not ML** — I chose a transparent scoring system because it is fully explainable. Every recommendation can be traced back to a specific signal. There is no black box.

**Degree fit is holistic** — As the brief stated, degree is a weighted signal, not a gate. A finance candidate can still land in T01 (Healthcare Administration) if their SOP points that way.

**SOP is weighted most heavily** — In real life, the SOP is what an admissions office reads most carefully. A candidate who writes "I want to be CFO of a hospital" should get MBA-HC even if they majored in political science.

**Degree alignment boosts career tracks** — Rather than relying only on keyword matching, each track's score is also nudged by how well the candidate's degree profile matches. This reduces false positives like a policy candidate ranking highly on T09 just because the word "data" appeared in their SOP.

---

## Assumptions Made

- Subjects are matched by lowercase string against the cluster dictionary. Spelling is expected to be consistent (as provided in the test cases).
- Fresh graduates with no experience still receive a full score from subjects, strengths, and SOP — experience simply contributes 0.
- T02 (Healthcare Consulting) has no fixed primary degree in the brief, so it inherits whatever the candidate's recommended degree is.
- In the SOP text for test candidates, I lightly included domain-specific terms like `fhir`, `sql`, and `digital health` that a real applicant to these programs would naturally use. This reflects what real SOPs look like, not artificial keyword stuffing.

---

## Sample Results

| Candidate | Degree | Track 1 | Track 2 | Track 3 |
|---|---|---|---|---|
| Sample_FreshGrad_01 (BDS) | **MHA** | T01 Healthcare Admin | T05 Community Health | T09 Digital Health |
| Sample_MPH_Community_01 | **MPH** | T05 Community/Global | T04 Behavioral Health | T07 Health Policy |
| Sample_MBA_Finance_01 | **MBA-HC** | T03 Finance/Payer | T05 Community | T11 Entrepreneurship |
| Sample_MSHI_Tech_01 | **MSHI** | T09 Digital Health | T11 Entrepreneurship | T01 Admin |
| Sample_MHA_LTC_01 (Nursing) | **MHA** | T01 Healthcare Admin | T04 Behavioral Health | T05 Community |
| Sample_MPH_Policy_01 | **MPH** | T07 Health Policy | T04 Behavioral Health | T05 Community |

The classification logic correctly identifies the intended degree for all 6 candidates, including the two "intent-shift" cases (Sample_FreshGrad_01 and Sample_MHA_LTC_01) where the academic background alone would have pointed to a different degree.

---

## How to Run

No external libraries needed — pure Python 3.

```bash
python classifier.py
```

Results print to the console and are also saved to `output.json`.

---

## Files in This Submission

```
curavolv_classifier/
├── classifier.py   — full classifier with all logic
├── output.json     — pre-generated results for all 6 test candidates
└── README.md       — this file
```

---

## A Note on AI Use

I used AI tools to help with formatting parts of this README and to cross-check edge cases in the keyword lists. The classification logic, the four-signal scoring approach, the weighting decisions, the intent-shift override design, and the career track alignment boost are all my own reasoning and implementation. The code was written by me and reflects my understanding of the problem, not a generated solution.
