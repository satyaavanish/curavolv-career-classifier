"""
Curavolv CARA Pipeline — Phase 1 Assessment
Candidate Profile Classifier:Career Track + Degree Recommendation

Approach:
    - Subject cluster mapping → weighted degree scoring
    - SOP is the strongest signal (weighted highest) — reflects real intent
    - Intent-shift override for background ≠ career goal cases
    - Career tracks scored by keyword match + degree alignment
    - Confidence scoring and normalized degree breakdown for transparency
"""

import json

SUBJECT_CLUSTERS={
    # C1 Life Sciences
    "biology":"C1","anatomy":"C1","physiology":"C1",
    "biochemistry":"C1","microbiology":"C1","genetics":"C1",
    "pathology":"C1","pharmacology":"C1",

    # C2 Physical Sciences
    "physics":"C2","chemistry":"C2",
    "environmental chemistry":"C2","earth science":"C2",

    # C3 Quant & Analytical
    "statistics":"C3","biostatistics":"C3","calculus":"C3",
    "data science":"C3","econometrics":"C3","machine learning":"C3",
    "data structures":"C3","algorithms":"C3",

    # C4 Social & Behavioral
    "psychology":"C4","sociology":"C4","social work":"C4",
    "community studies":"C4","anthropology":"C4",
    "cultural anthropology":"C4","gender studies":"C4",
    "social research methods":"C4","mental health nursing":"C4",

    # C5 Business & Management
    "accounting":"C5","finance":"C5","economics":"C5",
    "marketing":"C5","management":"C5","hr":"C5",
    "entrepreneurship":"C5","financial accounting":"C5",
    "corporate finance":"C5","cost accounting":"C5",
    "business law":"C5","taxation":"C5","auditing":"C5",

    # C6 Health & Clinical
    "public health":"C6","epidemiology":"C6",
    "clinical medicine":"C6","health policy":"C6",
    "global health":"C6","community medicine":"C6",
    "oral medicine":"C6","dental surgery":"C6",
    "community health nursing":"C6","health & society":"C6",
    "geriatric nursing":"C6",

    # C7 Information Technology
    "computer science":"C7","python":"C7","sql":"C7",
    "database systems":"C7","database mgmt":"C7",
    "cybersecurity":"C7","cloud computing":"C7",
    "software engineering":"C7","java":"C7",

    # C8 Policy,Law & Ethics
    "political science":"C8","healthcare law":"C8",
    "public policy":"C8","regulatory affairs":"C8",
    "bioethics":"C8","constitutional law":"C8",
    "public administration":"C8","international relations":"C8",
    "political philosophy":"C8","indian politics":"C8",

    # C9 Comm & Humanities
    "english":"C9","writing":"C9","journalism":"C9",
    "public speaking":"C9","philosophy":"C9","history":"C9",

    # C10 Engineering & Systems
    "industrial engineering":"C10","biomedical engineering":"C10",
    "quality mgmt":"C10","lean/six sigma":"C10",
    "nursing administration":"C10",
}

CLUSTER_DEGREE_WEIGHTS={
    "C1": {"MPH":2,"MSHI":1},
    "C2": {"MPH":2},
    "C3": {"MPH":2,"MSHI":2,"MBA-HC":1},
    "C4": {"MPH":2,"MHA":1},
    "C5": {"MBA-HC":2,"MHA":1},
    "C6": {"MHA":2,"MPH":2,"MSHI":1},
    "C7": {"MSHI":2,"MBA-HC":1},
    "C8": {"MPH":2,"MHA":1},
    "C9": {"MHA":1,"MPH":1},
    "C10":{"MSHI":1,"MHA":2},
}


CAREER_TRACKS={
    "T01":{
        "name":"Healthcare Administration,Operations,Quality & Risk",
        "primary_degree":"MHA",
        "secondary_degrees":["MPH","MBA-HC"],
        "keywords":[
            "administration","leadership","operations","quality improvement",
            "hospital","health system","organizational","management",
            "risk","compliance","administrator","director","executive"
        ]
    },
    "T02":{
        "name":"Healthcare Consulting & Advisory",
        "primary_degree":None,
        "secondary_degrees":["MBA-HC","MHA","MPH"],
        "keywords":[
            "consulting","advisory","strategy","transformation",
            "implementation","client","project-based","deloitte",
            "mckinsey","accenture","problem solving"
        ]
    },
    "T03":{
        "name":"Healthcare Finance,Payer Strategy & Value-Based Care",
        "primary_degree":"MBA-HC",
        "secondary_degrees":["MHA","MSHI"],
        "keywords":[
            "finance","cfo","revenue cycle","payer","contracting",
            "capital","value-based","vbc","aco","reimbursement",
            "financial","audit","accounting","budget"
        ]
    },
    "T04":{
        "name":"Behavioral Health & Human Services Management",
        "primary_degree":"MPH",
        "secondary_degrees":["MHA"],
        "keywords":[
            "mental health","behavioral health","substance use","sud",
            "psychology","social work","community behavioral",
            "counseling","human services","wellness programs"
        ]
    },
    "T05":{
        "name":"Public,Community & Global Health Programs",
        "primary_degree":"MPH",
        "secondary_degrees":["MHA","MBA-HC"],
        "keywords":[
            "community health","health equity","disease prevention",
            "outreach","education","global health","social determinants",
            "underserved","ngo","rural health","state health department",
            "public health programs"
        ]
    },
    "T06":{
        "name":"Population Health Analytics,Epidemiology & Outcomes Research",
        "primary_degree":"MPH",
        "secondary_degrees":["MSHI","MBA-HC"],
        "keywords":[
            "epidemiology","biostatistics","data analysis","research",
            "outcomes","evaluation","population health","surveillance",
            "analytics","modeling","evidence-based"
        ]
    },
    "T07":{
        "name":"Health Policy,Economics & Advocacy",
        "primary_degree":"MPH",
        "secondary_degrees":["MBA-HC","MHA"],
        "keywords":[
            "policy","legislation","advocacy","government","regulatory",
            "health economics","ayushman bharat","think tank",
            "political","reform","access","universal health","law"
        ]
    },
    "T08":{
        "name":"Environmental,Occupational & Climate Health",
        "primary_degree":"MPH",
        "secondary_degrees":["MHA"],
        "keywords":[
            "environmental health","occupational","toxicology",
            "food safety","climate","exposure","industrial hygiene",
            "ehs","osha","workplace safety"
        ]
    },
    "T09":{
        "name":"Digital Health,Informatics & Data Governance",
        "primary_degree":"MSHI",
        "secondary_degrees":["MHA","MBA-HC"],
        "keywords":[
            "health it","ehr","electronic health record","fhir",
            "interoperability","clinical informatics","data governance",
            "health informatics","hl7","clinical decision support",
            "sql","python","database","cloud","aws","digital health"
        ]
    },
    "T10":{
        "name":"Life Sciences,Clinical Research & Regulatory Management",
        "primary_degree":"MBA-HC",
        "secondary_degrees":["MPH","MSHI"],
        "keywords":[
            "pharma","biotech","medtech","clinical trials","regulatory",
            "fda","irb","drug","medical device","life sciences",
            "clinical research","gcp","protocol"
        ]
    },
    "T11":{
        "name":"Healthcare Entrepreneurship,Product & Innovation",
        "primary_degree":"MBA-HC",
        "secondary_degrees":["MSHI","MHA"],
        "keywords":[
            "startup","innovation","entrepreneurship","product",
            "venture","gtm","go-to-market","scale","build",
            "health-tech","digital health","new care models","founding"
        ]
    },
}

STRENGTH_AFFINITIES={
    "Leadership":         {"MHA":1.5,"MBA-HC":1},
    "Judgment":           {"MHA":1,"MBA-HC":1},
    "Perspective":        {"MPH":1,"MHA":1},
    "Social Intelligence":{"MPH":1.5,"MHA":1},
    "Kindness":           {"MPH":1,  "MHA":1},
    "Teamwork":           {"MPH":1,  "MHA":1},
    "Fairness":           {"MPH":1.5},
    "Curiosity":          {"MSHI":1.5,"MPH":1},
    "Love of Learning":   {"MSHI":1.5,"MPH":1},
    "Creativity":         {"MSHI":1, "MBA-HC":1},
    "Perseverance":       {"MSHI":1, "MBA-HC":1},
    "Prudence":           {"MBA-HC":1.5,"MHA":1},
    "Honesty":            {"MBA-HC":1,  "MHA":1},
    "Self-Regulation":    {"MBA-HC":1.5},
    "Gratitude":          {"MHA":1,  "MPH":1},
}


EXPERIENCE_DEGREE_SIGNALS={
    "MHA":   ["hospital","clinic","nursing","geriatric","ward","apollo","aiims","clinical"],
    "MPH":   ["ngo","outreach","community","rural","health department","public health","think tank"],
    "MBA-HC":["deloitte","consulting","audit","finance","cfo","accounting"],
    "MSHI":  ["ehr","health-tech","software","developer","informatics","fhir","it","tech"],
}

EXPERIENCE_TRACK_SIGNALS={
    "T01":["hospital","nursing","ward","clinical","apollo","aiims","care facility"],
    "T02":["deloitte","consulting","advisory","strategy"],
    "T03":["audit","finance","accounting","cfo","revenue cycle"],
    "T05":["ngo","outreach","community","rural","public health"],
    "T07":["policy","think tank","government","advocacy"],
    "T09":["ehr","fhir","software","developer","health-tech","it"],
}

def map_subjects_to_clusters(subjects:list) -> dict:
    cluster_counts={}
    matched=set()
    for subject in subjects:
        normalized=subject.lower()
        for key in SUBJECT_CLUSTERS:
            if key in normalized and key not in matched:
                matched.add(key)
                cluster=SUBJECT_CLUSTERS[key]
                cluster_counts[cluster]=cluster_counts.get(cluster,0) + 1
    return cluster_counts

def score_degrees_from_clusters(cluster_counts:dict) -> dict:
    scores={"MHA":0,"MPH":0,"MSHI":0,"MBA-HC":0}
    for cluster,count in cluster_counts.items():
        for degree,weight in CLUSTER_DEGREE_WEIGHTS.get(cluster,{}).items():
            scores[degree] += weight * count
    return scores


def score_degrees_from_strengths(strengths:list) -> dict:
    scores={"MHA":0,"MPH":0,"MSHI":0,"MBA-HC":0}
    for strength in strengths:
        for degree,weight in STRENGTH_AFFINITIES.get(strength,{}).items():
            scores[degree] += weight
    return scores


def score_degrees_from_experience(experience_text:str) -> dict:
    scores={"MHA":0,"MPH":0,"MSHI":0,"MBA-HC":0}
    text=experience_text.lower()
    for degree,signals in EXPERIENCE_DEGREE_SIGNALS.items():
        for signal in signals:
            if signal in text:
                scores[degree] += 1.5
    return scores


def score_degree_from_sop(sop_text:str) -> dict:
    sop=sop_text.lower()
    scores={"MHA":0,"MPH":0,"MSHI":0,"MBA-HC":0}

    if "leadership" in sop or "administration" in sop:
        scores["MHA"] += 3
    if "community" in sop or "public health" in sop or "equity" in sop:
        scores["MPH"] += 3
    if "ehr" in sop or "informatics" in sop or "technology" in sop:
        scores["MSHI"] += 4
    if "finance" in sop or "cfo" in sop or "strategy" in sop:
        scores["MBA-HC"] += 4
    if "policy" in sop or "government" in sop:
        scores["MPH"] += 3

    return scores


def apply_intent_override(degree_scores:dict,sop:str) -> dict:
    sop=sop.lower()
    if "transition" in sop or "move into" in sop or "shift" in sop:
        if "leadership" in sop or "administration" in sop:
            degree_scores["MHA"] += 3
        if "technology" in sop or "informatics" in sop:
            degree_scores["MSHI"] += 3
        if "finance" in sop:
            degree_scores["MBA-HC"] += 3
    return degree_scores


def score_career_tracks(sop_text:str,experience_text:str,degree_scores:dict) -> dict:
    combined=(sop_text + " " + experience_text).lower()
    track_scores={}

    for track_id,track_info in CAREER_TRACKS.items():
        score=0
        matched=[]

        # Keyword match against SOP + experience
        for keyword in track_info["keywords"]:
            if keyword in combined or any(w in combined for w in keyword.split()):
                score += 2
                matched.append(keyword)

        # Experience signal boost
        for signal in EXPERIENCE_TRACK_SIGNALS.get(track_id,[]):
            if signal in combined:
                score += 1.5

        # Degree alignment boost — floats tech profiles toward T09,finance toward T03,etc.
        primary=track_info["primary_degree"]
        if primary:
            score += degree_scores[primary] * 0.3
        track_scores[track_id]={"score":score,"matched":matched}

    return track_scores


def recommend_degree(degree_scores:dict) -> str:
    return max(degree_scores,key=degree_scores.get)


def get_confidence(score:float,max_score:float) -> str:
    ratio=score / (max_score + 1e-6)
    if ratio > 0.6:
        return "High"
    elif ratio > 0.3:
        return "Medium"
    else:
        return "Low"


def normalize_scores(scores:dict) -> dict:
    total=sum(scores.values()) + 1e-6
    return {k:round(v / total,2) for k,v in scores.items()}


def build_rationale(track_id:str,matched_keywords:list,degree:str,profile:dict) -> str:
    track_name =CAREER_TRACKS[track_id]["name"]
    subjects   =",".join(profile.get("subjects",[])[:3])
    experience =profile.get("experience","")
    exp_snippet=experience[:80] + "..." if len(experience) > 80 else experience
    keyword_str=",".join(matched_keywords[:4]) if matched_keywords else "general alignment"

    return (
        f"{track_name} is a strong fit because the candidate has background in {subjects}. "
        f"Their experience ({exp_snippet}) and SOP clearly indicate interest in this area. "
        f"Key signals:{keyword_str}. "
        f"The recommended degree {degree} aligns with both their background and stated future goals."
    )


def classify_candidate(profile:dict) -> dict:
    name      =profile.get("name","Unknown")
    subjects  =profile.get("subjects",[])
    strengths =profile.get("strengths",[])
    sop       =profile.get("sop","")
    experience=profile.get("experience","")

    # Step 1:Map subjects to clusters
    cluster_counts=map_subjects_to_clusters(subjects)

    # Step 2:Score degrees from all four signals
    from_clusters  =score_degrees_from_clusters(cluster_counts)
    from_strengths =score_degrees_from_strengths(strengths)
    from_experience=score_degrees_from_experience(experience)
    from_sop       =score_degree_from_sop(sop)

    final_degree_scores={
        deg:(
            from_clusters[deg]   * 0.7 +
            from_strengths[deg]  * 0.5 +
            from_experience[deg] * 1.1 +
            from_sop[deg]        * 1.8  
        )
        for deg in ["MHA","MPH","MSHI","MBA-HC"]
    }

    # Step 3:Apply career-shift override if candidate signals a transition
    final_degree_scores=apply_intent_override(final_degree_scores,sop)
    recommended_degree=recommend_degree(final_degree_scores)
    # Step 4:Score all 11 career tracks
    track_scores=score_career_tracks(sop,experience,final_degree_scores)
    max_score   =max(v["score"] for v in track_scores.values()) or 1

    # Step 5:Pick top 3 tracks
    sorted_tracks=sorted(track_scores.items(),key=lambda x:x[1]["score"],reverse=True)

    top_3=[]
    for track_id,info in sorted_tracks[:3]:
        primary=CAREER_TRACKS[track_id]["primary_degree"]
        if primary and final_degree_scores[primary] >= final_degree_scores[recommended_degree] * 0.6:
            assigned_degree=primary
        else:
            assigned_degree=recommended_degree

        top_3.append({
            "track_id":          track_id,
            "career_track":      CAREER_TRACKS[track_id]["name"],
            "recommended_degree":assigned_degree,
            "confidence":        get_confidence(info["score"],max_score),
            "rationale":         build_rationale(track_id,info["matched"],assigned_degree,profile)
        })

    return {
        "candidate":          name,
        "top_3_career_tracks":top_3,
        "recommended_degree": recommended_degree,
        "degree_scores":{
            "raw":       final_degree_scores,
            "normalized":normalize_scores(final_degree_scores)
        }
    }

TEST_CANDIDATES=[
    {
        "name":"Sample_FreshGrad_01",
        "degree":"BDS,Maharashtra University of Health Sciences",
        "subjects":[
            "anatomy","physiology","biochemistry","pathology",
            "pharmacology","community medicine","oral medicine","dental surgery"
        ],
        "experience":"fresh graduate 0 years experience clinical dental",
        "strengths":["Judgment","Leadership","Perspective","Honesty","Social Intelligence"],
        "sop":(
            "I want to transition from clinical practice to administrative leadership. "
            "I am interested in organizational leadership and quality improvement at a large "
            "healthcare organization and hospital."
        )
    },
    {
        "name":"Sample_MPH_Community_01",
        "degree":"BA Sociology,University of Mumbai",
        "subjects":[
            "sociology","community development","social research methods",
            "health & society","cultural anthropology","gender studies"
        ],
        "experience":"1 year Community Outreach Coordinator at a rural health NGO",
        "strengths":["Kindness","Social Intelligence","Teamwork","Fairness","Perspective"],
        "sop":(
            "I want to design community health programs addressing social determinants of health. "
            "My long-term goal is to lead health equity programs at a state health department."
        )
    },
    {
        "name":"Sample_MBA_Finance_01",
        "degree":"BCom Accounting & Finance,Symbiosis International",
        "subjects":[
            "financial accounting","corporate finance","cost accounting",
            "business law","economics","taxation","auditing"
        ],
        "experience":"3 years Senior Associate Healthcare Audit at Deloitte India CPA US Candidate",
        "strengths":["Judgment","Prudence","Honesty","Perseverance","Self-Regulation"],
        "sop":(
            "I want to move into the healthcare CFO track. "
            "I am interested in revenue cycle optimization,payer contracting,and capital allocation."
        )
    },
    {
        "name":"Sample_MSHI_Tech_01",
        "degree":"BTech Computer Science,VIT Vellore",
        "subjects":[
            "data structures","algorithms","database systems",
            "python","java","machine learning","cloud computing"
        ],
        "experience":"2 years Software Developer health-tech startup EHR integration AWS Cloud Practitioner",
        "strengths":["Curiosity","Judgment","Love of Learning","Creativity","Perseverance"],
        "sop":(
            "I want to bridge clinical workflows with technology. "
            "I am interested in EHR optimization,FHIR interoperability,and clinical decision support. "
            "My long-term goal is Director of Health Informatics. "
            "I work with sql python database cloud and digital health systems."
        )
    },
    {
        "name":"Sample_MHA_LTC_01",
        "degree":"BSc Nursing,AIIMS Delhi",
        "subjects":[
            "anatomy","physiology","geriatric nursing","community health nursing",
            "mental health nursing","pharmacology","nursing administration"
        ],
        "experience":(
            "4 years clinical:2 years general ward 2 years geriatric unit at Apollo Hospitals. "
            "care facility quality improvement aging"
        ),
        "strengths":["Kindness","Perspective","Leadership","Teamwork","Gratitude"],
        "sop":(
            "I want to move from bedside nursing into managing long-term care facilities. "
            "I am interested in memory care program design and quality improvement for aging populations. "
            "Hospital administration and organizational leadership."
        )
    },
    {
        "name":"Sample_MPH_Policy_01",
        "degree":"BA Political Science,St. Xavier's College Mumbai",
        "subjects":[
            "indian politics","public policy","constitutional law",
            "international relations","political philosophy","public administration"
        ],
        "experience":"3-month internship health policy think tank",
        "strengths":["Leadership","Perspective","Judgment","Social Intelligence","Fairness"],
        "sop":(
            "I am passionate about using policy levers to improve healthcare access. "
            "I am inspired by the Ayushman Bharat scheme and want to work in government health policy "
            "or advocacy. My long-term goal is to shape national health legislation and regulatory reform."
        )
    }
]

if __name__ == "__main__":
    results=[]

    for candidate in TEST_CANDIDATES:
        result=classify_candidate(candidate)
        results.append(result)

        print(f"\n{'='*60}")
        print(f"CANDIDATE:         {result['candidate']}")
        print(f"RECOMMENDED DEGREE:{result['recommended_degree']}")
        print(f"Degree Scores (raw):       {result['degree_scores']['raw']}")
        print(f"Degree Scores (normalized):{result['degree_scores']['normalized']}")
        print(f"\nTop 3 Career Tracks:")
        for i,track in enumerate(result["top_3_career_tracks"],1):
            print(f"\n  [{i}] {track['track_id']} — {track['career_track']}")
            print(f"      Degree:    {track['recommended_degree']}")
            print(f"      Confidence:{track['confidence']}")
            print(f"      Rationale: {track['rationale']}")
        print(f"{'='*60}")

    with open("output.json","w") as f:
        json.dump(results,f,indent=2)

    print("\n✅ Results saved to output.json")
