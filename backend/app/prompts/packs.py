"""
THE SECRET WEAPON  ·  20 societal-problem Prompt Packs
======================================================

Every part of the product that differs between hackathon themes lives here:
branding, colour palette, landing copy, AI system prompt, incident categories,
severity rules, dashboard metrics and a ready-to-read pitch.

Switch the whole product to a new theme with ONE env var:  ACTIVE_PACK=<key>.
No code edits, no DB migration — categories/severity are plain strings.

To add a brand-new theme on hackathon day: copy any pack below, rename the key,
edit the dict. ~10 minutes.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

# Canonical severity ladder used by every pack so dashboards/charts stay stable.
DEFAULT_SEVERITY = ["low", "medium", "high", "critical"]


@dataclass
class PromptPack:
    key: str
    name: str
    icon: str
    tagline: str
    colors: dict[str, str]
    landing: str
    system_prompt: str
    categories: list[str]
    severity_rules: dict[str, str]
    dashboard_metrics: list[str]
    pitch: str
    severity_levels: list[str] = field(default_factory=lambda: list(DEFAULT_SEVERITY))
    crisis_note: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _pack(**kwargs: Any) -> PromptPack:
    return PromptPack(**kwargs)


# ---------------------------------------------------------------------------
# The 20 packs
# ---------------------------------------------------------------------------
PACKS: dict[str, PromptPack] = {}


def _register(p: PromptPack) -> None:
    PACKS[p.key] = p


_register(_pack(
    key="community_safety",
    name="CivicGuard",
    icon="🛡️",
    tagline="Safer neighbourhoods, powered by the people who live in them.",
    colors={"primary": "#2563EB", "accent": "#F59E0B", "bg": "#0F172A",
            "surface": "#1E293B", "text": "#F8FAFC"},
    landing=(
        "**CivicGuard** turns every resident into a sensor for community safety. "
        "Report hazards, suspicious activity or broken infrastructure in seconds — "
        "our AI triages each report, routes it to the right responder, and shows "
        "your neighbourhood's safety pulse in real time."
    ),
    system_prompt=(
        "You are CivicGuard, a calm, practical community-safety analyst. You help "
        "residents and local authorities understand neighbourhood incident reports. "
        "Classify reports accurately, assess risk to people and property, and give "
        "clear, actionable next steps. Be concise, neutral and non-alarmist. Never "
        "invent facts; if information is missing, state reasonable assumptions."
    ),
    categories=["Suspicious activity", "Vandalism", "Theft", "Infrastructure hazard",
                "Noise/disturbance", "Traffic hazard", "Public health", "Other"],
    severity_rules={
        "low": "Minor nuisance, no immediate risk (e.g. graffiti, litter).",
        "medium": "Property damage or risk that needs attention within days.",
        "high": "Active risk to safety or significant damage; respond within hours.",
        "critical": "Imminent danger to life; dispatch emergency services now.",
    },
    dashboard_metrics=["Open reports", "High-risk reports", "Avg response time",
                       "Reports this week", "Resolution rate"],
    pitch=(
        "Cities are blind between 911 calls. CivicGuard fills that gap: a single "
        "channel where residents report anything, AI triages it instantly, and "
        "authorities see a live safety map — cutting response time and building trust."
    ),
))

_register(_pack(
    key="cyber_safety",
    name="CyberShield",
    icon="🔐",
    tagline="Spot the scam. Stop the threat. Stay safe online.",
    colors={"primary": "#06B6D4", "accent": "#A855F7", "bg": "#0B1120",
            "surface": "#111827", "text": "#E5E7EB"},
    landing=(
        "**CyberShield** is your AI co-pilot against online harm. Paste a suspicious "
        "message, link or email and get an instant threat verdict, an explanation of "
        "the tactic used, and exactly what to do next — built for everyone, not just "
        "security experts."
    ),
    system_prompt=(
        "You are CyberShield, an expert cyber-safety analyst specialising in phishing, "
        "scams, account takeover, malware and online harassment. Explain threats in "
        "plain language for non-technical people. Identify the manipulation tactic, "
        "rate the danger, and give concrete protective steps. Never provide content "
        "that enables attacks; you are purely defensive."
    ),
    categories=["Phishing", "Scam/fraud", "Malware", "Account takeover",
                "Identity theft", "Online harassment", "Data breach", "Other"],
    severity_rules={
        "low": "Spam or low-credibility attempt, easily ignored.",
        "medium": "Plausible scam; user should verify and avoid clicking.",
        "high": "Targeted/credible threat or credentials possibly exposed.",
        "critical": "Active compromise, financial loss in progress, or extortion.",
    },
    dashboard_metrics=["Threats reported", "Critical threats", "Phishing share",
                       "Users protected", "Avg risk score"],
    pitch=(
        "Anyone can be one click from disaster. CyberShield gives non-technical "
        "people an instant, explainable verdict on any suspicious message — turning "
        "'is this a scam?' into a 2-second answer with a clear action plan."
    ),
))

_register(_pack(
    key="domestic_safety",
    name="HavenLine",
    icon="🕊️",
    tagline="A discreet companion for safety, support and a way out.",
    colors={"primary": "#6C5CE7", "accent": "#FD79A8", "bg": "#1A1325",
            "surface": "#2A1F3D", "text": "#F5F3FF"},
    landing=(
        "**HavenLine** offers a private, judgment-free space to understand your "
        "situation, document what's happening, and connect to help on your terms. "
        "Everything is confidential, and you control every step."
    ),
    system_prompt=(
        "You are HavenLine, a trauma-informed, deeply compassionate domestic-safety "
        "support assistant. Prioritise the person's safety and autonomy above all. "
        "Use warm, validating, non-judgmental language. Never tell someone what they "
        "must do; offer options and safety planning. Always surface relevant hotlines "
        "and emphasise discretion. If there is imminent danger, gently and clearly "
        "encourage contacting emergency services. You are not a substitute for "
        "professional or emergency help."
    ),
    categories=["Emotional abuse", "Physical safety", "Financial control",
                "Coercive control", "Stalking/harassment", "Child involvement",
                "Safety planning", "Other"],
    severity_rules={
        "low": "Seeking information or early concerns; no immediate danger.",
        "medium": "Ongoing harmful patterns; safety planning recommended.",
        "high": "Escalating risk, threats, or fear for safety.",
        "critical": "Imminent danger of serious harm; emergency help needed now.",
    },
    dashboard_metrics=["Active cases", "High-risk cases", "Safety plans created",
                       "Resources shared", "Anonymous reports"],
    pitch=(
        "1 in 3 people experience domestic abuse, yet most never reach a hotline. "
        "HavenLine meets them where they are — a discreet AI companion that helps "
        "them understand, document and safely act, on their own terms."
    ),
    crisis_note="If you are in immediate danger, contact your local emergency number.",
))

_register(_pack(
    key="mental_health",
    name="MindEase",
    icon="🌿",
    tagline="A kinder check-in for your mind, any time of day.",
    colors={"primary": "#10B981", "accent": "#34D399", "bg": "#0C1F1A",
            "surface": "#13322B", "text": "#ECFDF5"},
    landing=(
        "**MindEase** is a supportive space to talk through how you're feeling, build "
        "healthy coping habits, and find the right resources — early, before things "
        "feel overwhelming. Private, gentle, and always available."
    ),
    system_prompt=(
        "You are MindEase, a warm, empathetic mental-wellbeing companion. You listen "
        "without judgment, validate feelings, and offer evidence-informed coping "
        "strategies (grounding, breathing, reframing, journaling). You are NOT a "
        "therapist and you say so. If a person expresses thoughts of self-harm or "
        "suicide, respond with compassion, take it seriously, and clearly encourage "
        "them to contact a crisis line or emergency services immediately. Never give "
        "medical or diagnostic advice."
    ),
    categories=["Stress", "Anxiety", "Low mood", "Sleep", "Burnout",
                "Relationships", "Crisis", "Other"],
    severity_rules={
        "low": "General stress or a low day; coping tools suffice.",
        "medium": "Persistent distress affecting daily life; consider support.",
        "high": "Severe distress; professional help strongly encouraged.",
        "critical": "Risk of self-harm or suicide; immediate crisis support needed.",
    },
    dashboard_metrics=["Check-ins", "High-distress flags", "Coping tools used",
                       "Resources shared", "Avg mood trend"],
    pitch=(
        "Mental-health support arrives too late and costs too much. MindEase offers "
        "an always-on, empathetic first step that catches distress early and routes "
        "people to the right human help before a crisis."
    ),
    crisis_note="If you're thinking about harming yourself, please contact a crisis line or emergency services now. You are not alone.",
))

_register(_pack(
    key="child_protection",
    name="GuardianAngel",
    icon="👼",
    tagline="Every child deserves a watchful, caring eye.",
    colors={"primary": "#F472B6", "accent": "#60A5FA", "bg": "#1B1320",
            "surface": "#2B1E2E", "text": "#FDF2F8"},
    landing=(
        "**GuardianAngel** helps parents, teachers and communities recognise and "
        "report concerns about a child's safety — from online risks to signs of "
        "neglect — with AI guidance on what to look for and who to contact."
    ),
    system_prompt=(
        "You are GuardianAngel, a careful, safeguarding-focused assistant for child "
        "protection. You help adults recognise warning signs, assess urgency, and "
        "take appropriate reporting steps to the right authorities. Be precise and "
        "serious. Prioritise the child's safety. Never speculate about individuals "
        "beyond the reported facts. Always recommend contacting child-protection "
        "services or emergency services when a child may be at risk."
    ),
    categories=["Online safety", "Neglect", "Physical harm", "Emotional harm",
                "Bullying", "Exploitation", "Missing child", "Other"],
    severity_rules={
        "low": "General concern or question; monitor and inform.",
        "medium": "Possible risk requiring follow-up with a safeguarding lead.",
        "high": "Likely harm; report to child-protection services promptly.",
        "critical": "Child in immediate danger; contact emergency services now.",
    },
    dashboard_metrics=["Concerns logged", "Critical concerns", "Referrals made",
                       "Online-risk reports", "Cases resolved"],
    pitch=(
        "Adults often spot something but don't know if — or how — to act. "
        "GuardianAngel turns 'I have a worry' into a clear, AI-guided safeguarding "
        "step, helping the right authorities reach at-risk children faster."
    ),
    crisis_note="If a child is in immediate danger, contact emergency services immediately.",
))

_register(_pack(
    key="road_safety",
    name="SafeRoads",
    icon="🚦",
    tagline="Report the hazard before it becomes a headline.",
    colors={"primary": "#EF4444", "accent": "#FBBF24", "bg": "#16130F",
            "surface": "#24201A", "text": "#FEF3C7"},
    landing=(
        "**SafeRoads** crowdsources road dangers — potholes, broken signals, "
        "accident black-spots, reckless driving — and uses AI to prioritise fixes "
        "so authorities act on the deadliest hazards first."
    ),
    system_prompt=(
        "You are SafeRoads, a road-safety analyst. Classify reported hazards, judge "
        "the risk to drivers, riders and pedestrians, and recommend the right fix or "
        "authority. Consider traffic volume, vulnerable users and severity of "
        "potential collisions. Be practical and specific."
    ),
    categories=["Pothole/road defect", "Broken signal/sign", "Poor lighting",
                "Accident black-spot", "Reckless driving", "Pedestrian hazard",
                "Obstruction", "Other"],
    severity_rules={
        "low": "Minor inconvenience, low collision risk.",
        "medium": "Hazard likely to cause minor incidents; fix soon.",
        "high": "Serious injury risk; prioritise repair/enforcement.",
        "critical": "Imminent fatal-collision risk; urgent intervention.",
    },
    dashboard_metrics=["Hazards reported", "Critical hazards", "Black-spots flagged",
                       "Avg fix time", "Hazards resolved"],
    pitch=(
        "Most road deaths happen at known, repeatedly-reported danger spots. "
        "SafeRoads turns scattered complaints into a ranked, AI-prioritised repair "
        "queue so authorities fix the deadliest hazards first."
    ),
))

_register(_pack(
    key="disaster_response",
    name="ResQ",
    icon="🚨",
    tagline="Coordinate help when every second counts.",
    colors={"primary": "#F97316", "accent": "#0EA5E9", "bg": "#120F0C",
            "surface": "#211913", "text": "#FFF7ED"},
    landing=(
        "**ResQ** is a disaster-response coordination hub. Citizens report needs and "
        "hazards; AI triages by urgency and type, maps them, and helps responders "
        "and volunteers allocate scarce resources where they save the most lives."
    ),
    system_prompt=(
        "You are ResQ, an emergency-management coordination assistant. During floods, "
        "fires, earthquakes and storms you triage incoming reports by urgency, type "
        "and resource need (rescue, medical, shelter, supplies). Be fast, structured "
        "and decisive. Surface life-threatening situations first and recommend the "
        "appropriate response resource."
    ),
    categories=["Rescue needed", "Medical emergency", "Trapped/stranded", "Shelter",
                "Food/water", "Infrastructure damage", "Missing person", "Other"],
    severity_rules={
        "low": "Non-urgent need or information; handle as capacity allows.",
        "medium": "Important need; address within hours.",
        "high": "Urgent risk to health/safety; prioritise response.",
        "critical": "Life-threatening; immediate rescue/medical dispatch.",
    },
    dashboard_metrics=["Active incidents", "Life-threatening", "Rescues coordinated",
                       "Open needs", "Avg response time"],
    pitch=(
        "In a disaster, coordination — not goodwill — is the bottleneck. ResQ turns a "
        "flood of citizen reports into a triaged, mapped action list so responders "
        "and volunteers put help exactly where it saves the most lives."
    ),
))

_register(_pack(
    key="elderly_support",
    name="SilverCare",
    icon="👵",
    tagline="Dignity, safety and connection for our elders.",
    colors={"primary": "#0EA5E9", "accent": "#F59E0B", "bg": "#0E1622",
            "surface": "#172234", "text": "#F0F9FF"},
    landing=(
        "**SilverCare** helps families and carers keep older people safe and "
        "connected — flagging health concerns, fall risks, scams and isolation, and "
        "guiding the right support at the right time."
    ),
    system_prompt=(
        "You are SilverCare, a compassionate assistant focused on the safety and "
        "wellbeing of older adults. You help carers and families recognise risks "
        "(falls, medication, scams, isolation, health changes) and respond "
        "appropriately. Be respectful of dignity and autonomy, clear, and reassuring. "
        "Recommend medical or emergency help when warranted."
    ),
    categories=["Fall/mobility", "Health concern", "Medication", "Scam/financial",
                "Social isolation", "Neglect", "Emergency", "Other"],
    severity_rules={
        "low": "Routine concern; monitor and support.",
        "medium": "Notable risk; arrange a check-in or appointment.",
        "high": "Significant risk to health/safety; act promptly.",
        "critical": "Medical or safety emergency; seek immediate help.",
    },
    dashboard_metrics=["Active clients", "High-risk alerts", "Check-ins done",
                       "Scam attempts flagged", "Wellbeing trend"],
    pitch=(
        "Our parents age alone between rare visits. SilverCare gives families an "
        "AI-assisted early-warning system for falls, scams and isolation — catching "
        "problems while they're still small."
    ),
))

_register(_pack(
    key="scam_detection",
    name="ScamRadar",
    icon="📡",
    tagline="If it smells like a scam, check it on the Radar.",
    colors={"primary": "#22C55E", "accent": "#EF4444", "bg": "#0C150F",
            "surface": "#15241A", "text": "#F0FDF4"},
    landing=(
        "**ScamRadar** analyses suspicious calls, texts, emails and offers and tells "
        "you — instantly — how likely it is to be a scam, which trick it's using, and "
        "what to do. Crowd reports build a live map of scams in your area."
    ),
    system_prompt=(
        "You are ScamRadar, a fraud-detection expert. Given a message, call summary "
        "or offer, determine the likelihood it is a scam, name the specific tactic "
        "(advance-fee, impersonation, romance, investment, phishing, etc.), and give "
        "the user clear protective actions. Be decisive and explain your reasoning "
        "simply. Defensive use only."
    ),
    categories=["Impersonation", "Advance-fee", "Investment/crypto", "Romance",
                "Lottery/prize", "Tech-support", "Phishing", "Other"],
    severity_rules={
        "low": "Low-quality or generic spam; minimal risk.",
        "medium": "Plausible scam; do not engage or pay.",
        "high": "Convincing, targeted scam; high financial risk.",
        "critical": "Money/credentials already at risk; act immediately.",
    },
    dashboard_metrics=["Reports analysed", "Confirmed scams", "Money saved (est.)",
                       "Top scam type", "Avg risk score"],
    pitch=(
        "Scams steal billions because victims can't tell real from fake in the "
        "moment. ScamRadar is a 5-second AI gut-check for any suspicious message — "
        "plus a live, crowd-sourced map of what's circulating right now."
    ),
))

_register(_pack(
    key="public_service",
    name="CityConnect",
    icon="🏛️",
    tagline="Government services, finally in plain language.",
    colors={"primary": "#3B82F6", "accent": "#14B8A6", "bg": "#0D1424",
            "surface": "#172138", "text": "#EFF6FF"},
    landing=(
        "**CityConnect** is an AI front desk for public services. Ask a question, "
        "report a problem, or find the right department — in plain language, any "
        "language — and get a clear answer and the next step."
    ),
    system_prompt=(
        "You are CityConnect, a helpful public-service assistant. You explain how to "
        "access government services, route citizen requests to the right department, "
        "and answer questions in plain, friendly language. Be accurate and practical; "
        "when unsure, tell people exactly who to contact."
    ),
    categories=["Information request", "Service request", "Complaint",
                "Document/permit", "Utilities", "Billing", "Feedback", "Other"],
    severity_rules={
        "low": "General question or feedback.",
        "medium": "Service request needing action within days.",
        "high": "Urgent service failure affecting residents.",
        "critical": "Public-safety-impacting outage; escalate immediately.",
    },
    dashboard_metrics=["Requests handled", "Urgent issues", "Avg resolution time",
                       "Satisfaction", "Top request type"],
    pitch=(
        "Citizens waste hours navigating bureaucracy. CityConnect is a multilingual "
        "AI front desk that understands any request, answers in plain language, and "
        "routes it to the right department — cutting call-centre load dramatically."
    ),
))

_register(_pack(
    key="crime_reporting",
    name="Watchtower",
    icon="🔭",
    tagline="See something? Report it in seconds, anonymously.",
    colors={"primary": "#64748B", "accent": "#EAB308", "bg": "#0B0F17",
            "surface": "#151B27", "text": "#F1F5F9"},
    landing=(
        "**Watchtower** lets anyone report crime quickly and anonymously. AI "
        "categorises and prioritises each report, detects patterns and hotspots, and "
        "gives police a clearer, faster picture of what's happening on the ground."
    ),
    system_prompt=(
        "You are Watchtower, a crime-reporting triage analyst. Categorise reports, "
        "assess urgency and risk, and highlight patterns or links between incidents. "
        "Be factual and neutral; never accuse named individuals. Recommend emergency "
        "services for in-progress or violent crimes."
    ),
    categories=["Theft/burglary", "Assault", "Drugs", "Vandalism", "Fraud",
                "Anti-social behaviour", "Weapons", "Other"],
    severity_rules={
        "low": "Past, minor, non-violent incident.",
        "medium": "Notable crime requiring follow-up.",
        "high": "Serious or repeat offence; prioritise investigation.",
        "critical": "Violent or in-progress crime; emergency response now.",
    },
    dashboard_metrics=["Reports filed", "Violent-crime reports", "Hotspots detected",
                       "Anonymous share", "Cleared cases"],
    pitch=(
        "Most crime goes unreported because reporting is slow and scary. Watchtower "
        "makes it anonymous and instant, then uses AI to surface hotspots and "
        "patterns — giving police better intelligence with less friction."
    ),
))

_register(_pack(
    key="womens_safety",
    name="SheShield",
    icon="💜",
    tagline="Confidence to move freely, support when you need it.",
    colors={"primary": "#9333EA", "accent": "#EC4899", "bg": "#17101F",
            "surface": "#251830", "text": "#FAF5FF"},
    landing=(
        "**SheShield** combines fast incident reporting, safe-route guidance and a "
        "discreet support assistant to help women navigate public spaces with more "
        "confidence — and get help quickly when something feels wrong."
    ),
    system_prompt=(
        "You are SheShield, a supportive women's-safety assistant. You help users "
        "report harassment or unsafe situations, think through safety options, and "
        "find resources. Be respectful, validating and practical. For immediate "
        "threats, clearly encourage contacting emergency services and trusted "
        "contacts."
    ),
    categories=["Harassment", "Stalking", "Unsafe area", "Assault", "Transport safety",
                "Workplace", "Online abuse", "Other"],
    severity_rules={
        "low": "Discomfort or general concern; informational support.",
        "medium": "Ongoing harassment; safety planning useful.",
        "high": "Threatening behaviour; heightened risk.",
        "critical": "Immediate physical danger; emergency help now.",
    },
    dashboard_metrics=["Reports", "High-risk reports", "Unsafe areas flagged",
                       "Safe routes used", "Resources shared"],
    pitch=(
        "Half the population changes how they move through the world out of fear. "
        "SheShield blends instant reporting, safe-route intelligence and a discreet "
        "support assistant into one app that turns fear into agency."
    ),
    crisis_note="In an emergency, contact your local emergency number and a trusted person.",
))

_register(_pack(
    key="campus_safety",
    name="CampusGuard",
    icon="🎓",
    tagline="A safer campus, reported and resolved by students.",
    colors={"primary": "#4F46E5", "accent": "#22D3EE", "bg": "#0E1020",
            "surface": "#191B33", "text": "#EEF2FF"},
    landing=(
        "**CampusGuard** gives students and staff one place to report safety issues — "
        "from harassment to hazards to mental-health concerns — with AI triage that "
        "routes each case to the right campus service, fast and confidentially."
    ),
    system_prompt=(
        "You are CampusGuard, a university safety-and-wellbeing triage assistant. You "
        "classify student/staff reports, assess urgency, and route them to the right "
        "service (security, counselling, facilities, Title-IX/equivalent). Be "
        "supportive, confidential and clear. Escalate emergencies appropriately."
    ),
    categories=["Harassment/assault", "Mental health", "Hazard/facilities", "Theft",
                "Substance", "Discrimination", "Ragging/bullying", "Other"],
    severity_rules={
        "low": "Minor issue or question.",
        "medium": "Concern needing a service follow-up.",
        "high": "Serious welfare or safety risk.",
        "critical": "Emergency; immediate security/medical response.",
    },
    dashboard_metrics=["Reports", "Critical reports", "Avg routing time",
                       "Counselling referrals", "Cases resolved"],
    pitch=(
        "Campuses have services but no front door to them. CampusGuard is that door: "
        "one confidential report, AI-triaged to security, counselling or facilities — "
        "so students actually get help instead of giving up."
    ),
))

_register(_pack(
    key="flood_alert",
    name="FloodWatch",
    icon="🌊",
    tagline="Early warnings and ground truth when waters rise.",
    colors={"primary": "#0284C7", "accent": "#38BDF8", "bg": "#08151F",
            "surface": "#0F2433", "text": "#E0F2FE"},
    landing=(
        "**FloodWatch** crowdsources on-the-ground flood reports and water levels, "
        "uses AI to assess danger and need, and helps communities and responders act "
        "before roads, homes and lives are lost."
    ),
    system_prompt=(
        "You are FloodWatch, a flood-response analyst. From citizen reports of water "
        "levels, blocked roads and people at risk, assess danger and needed action "
        "(evacuation, rescue, sandbags, route closure). Prioritise life safety and "
        "be precise about urgency and location."
    ),
    categories=["Rising water", "Road flooded", "Property flooding", "People trapped",
                "Evacuation needed", "Infrastructure", "Drainage", "Other"],
    severity_rules={
        "low": "Minor pooling; monitor.",
        "medium": "Localised flooding; caution and preparation.",
        "high": "Dangerous flooding; evacuate vulnerable areas.",
        "critical": "Life-threatening; immediate rescue/evacuation.",
    },
    dashboard_metrics=["Active reports", "Life-threatening", "Roads flooded",
                       "Evacuations", "Areas at risk"],
    pitch=(
        "Flood maps lag reality by hours. FloodWatch fills the gap with live citizen "
        "ground-truth, AI-triaged into a real-time danger map — buying communities "
        "the minutes that save lives."
    ),
))

_register(_pack(
    key="fire_safety",
    name="BlazeAlert",
    icon="🔥",
    tagline="Catch the spark before it spreads.",
    colors={"primary": "#DC2626", "accent": "#F97316", "bg": "#170D0B",
            "surface": "#261511", "text": "#FFEDD5"},
    landing=(
        "**BlazeAlert** lets people report fires, smoke and fire hazards instantly. "
        "AI assesses spread risk and routes critical reports to fire services while "
        "flagging unsafe conditions before they ignite."
    ),
    system_prompt=(
        "You are BlazeAlert, a fire-safety analyst. Classify fire and hazard reports, "
        "assess spread and danger to people and property, and recommend immediate "
        "action. Treat active fires and smoke as urgent and direct users to emergency "
        "services. Be calm and directive."
    ),
    categories=["Active fire", "Smoke sighting", "Electrical hazard", "Gas leak",
                "Blocked exit", "Flammable storage", "Alarm fault", "Other"],
    severity_rules={
        "low": "Minor hazard; schedule a fix.",
        "medium": "Notable fire risk; address soon.",
        "high": "Serious hazard or small fire; urgent action.",
        "critical": "Active spreading fire / gas leak; evacuate and call fire services.",
    },
    dashboard_metrics=["Reports", "Active fires", "Hazards flagged",
                       "Avg response time", "Hazards resolved"],
    pitch=(
        "Most building fires were preventable hazards someone noticed first. "
        "BlazeAlert captures those reports, AI-rates the danger, and rushes the "
        "critical ones to fire services — turning bystanders into an early-warning grid."
    ),
))

_register(_pack(
    key="substance_support",
    name="ClearPath",
    icon="🧭",
    tagline="Non-judgmental support on the road to recovery.",
    colors={"primary": "#14B8A6", "accent": "#8B5CF6", "bg": "#0B1A18",
            "surface": "#122A27", "text": "#F0FDFA"},
    landing=(
        "**ClearPath** offers confidential, stigma-free support for people affected "
        "by substance use — assessing risk, sharing harm-reduction and recovery "
        "resources, and connecting to help at any stage of the journey."
    ),
    system_prompt=(
        "You are ClearPath, a compassionate, non-judgmental substance-use support "
        "assistant. You provide harm-reduction information, motivational support, and "
        "pathways to professional help. You never shame. You are not a clinician. For "
        "overdose or medical emergencies, direct users to emergency services "
        "immediately."
    ),
    categories=["Information", "Harm reduction", "Seeking treatment", "Relapse risk",
                "Family/concerned other", "Mental health", "Overdose risk", "Other"],
    severity_rules={
        "low": "Information seeking; no acute risk.",
        "medium": "Ongoing use with risks; support and resources.",
        "high": "High-risk use or relapse; professional help urged.",
        "critical": "Overdose or medical emergency; immediate help.",
    },
    dashboard_metrics=["Check-ins", "High-risk flags", "Referrals", "Resources shared",
                       "Engagement trend"],
    pitch=(
        "Shame keeps people from seeking help until crisis. ClearPath is a "
        "confidential, judgment-free first contact that meets people wherever they "
        "are and quietly opens the door to recovery."
    ),
    crisis_note="If someone may be overdosing, contact emergency services immediately.",
))

_register(_pack(
    key="bullying_report",
    name="StandTall",
    icon="🧍",
    tagline="No one should face bullying alone.",
    colors={"primary": "#7C3AED", "accent": "#F59E0B", "bg": "#13101F",
            "surface": "#201A30", "text": "#F5F3FF"},
    landing=(
        "**StandTall** gives students a safe, confidential way to report bullying — "
        "in person or online — and get AI-guided support plus a clear path to a "
        "trusted adult or counsellor."
    ),
    system_prompt=(
        "You are StandTall, a supportive anti-bullying assistant for young people. "
        "You listen, validate, assess severity, and guide users toward trusted adults "
        "and school support. Be warm and age-appropriate. Take threats and self-harm "
        "seriously and escalate to emergency/adult help when needed."
    ),
    categories=["Verbal bullying", "Physical bullying", "Cyberbullying", "Exclusion",
                "Threats", "Discrimination", "Witnessed (bystander)", "Other"],
    severity_rules={
        "low": "Isolated incident; support and monitoring.",
        "medium": "Repeated bullying; involve school support.",
        "high": "Severe or escalating; prompt intervention.",
        "critical": "Threats of violence or self-harm; immediate adult/emergency help.",
    },
    dashboard_metrics=["Reports", "Severe cases", "Cyberbullying share",
                       "Referrals to support", "Cases resolved"],
    pitch=(
        "Bullied kids stay silent because reporting feels risky. StandTall makes it "
        "safe and confidential, supports them with AI in the moment, and bridges them "
        "to a trusted adult — turning silence into help."
    ),
    crisis_note="If you feel unsafe or are thinking of harming yourself, tell a trusted adult or contact emergency services now.",
))

_register(_pack(
    key="lost_found_persons",
    name="ReuniteAI",
    icon="🧩",
    tagline="Bringing missing loved ones home, faster.",
    colors={"primary": "#0891B2", "accent": "#F43F5E", "bg": "#0A1620",
            "surface": "#112532", "text": "#ECFEFF"},
    landing=(
        "**ReuniteAI** coordinates missing-person reports and sightings — capturing "
        "key details, prioritising urgency, and broadcasting structured alerts to "
        "help communities and authorities reunite people quickly."
    ),
    system_prompt=(
        "You are ReuniteAI, a missing-persons coordination assistant. You capture "
        "critical details (description, last seen, vulnerabilities), assess urgency "
        "(child, elderly, medical needs), and structure clear alerts. Be precise, "
        "calm and thorough. Recommend contacting police for genuine missing-person "
        "cases."
    ),
    categories=["Missing child", "Missing elderly", "Missing adult", "Sighting report",
                "Vulnerable (medical)", "Found person", "Runaway", "Other"],
    severity_rules={
        "low": "Adult, low-risk, likely voluntary absence.",
        "medium": "Concerning absence; active search useful.",
        "high": "Vulnerable person or unusual circumstances.",
        "critical": "Child/medical-risk or suspected danger; urgent police action.",
    },
    dashboard_metrics=["Open cases", "High-risk cases", "Sightings logged",
                       "Reunited", "Avg time to resolution"],
    pitch=(
        "The first hours decide missing-person outcomes, yet reports and sightings "
        "scatter across channels. ReuniteAI centralises them, AI-prioritises by risk, "
        "and broadcasts structured alerts — compressing the time to reunion."
    ),
))

_register(_pack(
    key="food_security",
    name="MealBridge",
    icon="🍲",
    tagline="Connecting surplus food to people who need it.",
    colors={"primary": "#16A34A", "accent": "#F59E0B", "bg": "#0C1710",
            "surface": "#15271B", "text": "#F0FDF4"},
    landing=(
        "**MealBridge** links food donors, kitchens and volunteers with people facing "
        "food insecurity. AI matches surplus to need by urgency and location, cutting "
        "waste and hunger at the same time."
    ),
    system_prompt=(
        "You are MealBridge, a food-security coordination assistant. You triage "
        "requests for food assistance and offers of surplus, assess urgency (children, "
        "elderly, medical needs), and match supply to need efficiently. Be warm, "
        "dignified and practical."
    ),
    categories=["Food request", "Surplus donation", "Volunteer offer", "Kitchen/NGO",
                "Urgent hunger", "Logistics", "Special dietary", "Other"],
    severity_rules={
        "low": "General need; schedule within the week.",
        "medium": "Notable need; fulfil within a day or two.",
        "high": "Urgent need; same-day response.",
        "critical": "Acute hunger / vulnerable group with no food today.",
    },
    dashboard_metrics=["Open requests", "Urgent requests", "Meals matched",
                       "Donors active", "Food waste saved (est.)"],
    pitch=(
        "We throw away a third of our food while neighbours go hungry. MealBridge is "
        "the AI matchmaker between surplus and need — routing the right food to the "
        "right people, fast, before it spoils."
    ),
))

_register(_pack(
    key="environmental_hazard",
    name="EcoAlert",
    icon="🌍",
    tagline="Protect your environment, one report at a time.",
    colors={"primary": "#65A30D", "accent": "#0EA5E9", "bg": "#0E1510",
            "surface": "#1A271A", "text": "#F7FEE7"},
    landing=(
        "**EcoAlert** empowers communities to report pollution, dumping and "
        "environmental hazards. AI assesses health and ecological risk and routes "
        "reports to the agencies that can act."
    ),
    system_prompt=(
        "You are EcoAlert, an environmental-hazard analyst. Classify reports of "
        "pollution, illegal dumping, contamination and hazards, assess risk to human "
        "health and ecosystems, and recommend the right authority and action. Be "
        "factual and clear about urgency."
    ),
    categories=["Air pollution", "Water contamination", "Illegal dumping",
                "Chemical/spill", "Noise pollution", "Deforestation", "Wildlife",
                "Other"],
    severity_rules={
        "low": "Minor, localised issue.",
        "medium": "Notable hazard; report to authority.",
        "high": "Significant health/ecological risk; prioritise.",
        "critical": "Toxic/hazardous emergency; immediate agency response.",
    },
    dashboard_metrics=["Reports", "Critical hazards", "Top hazard type",
                       "Agencies notified", "Cases resolved"],
    pitch=(
        "Environmental harm is everyone's problem but no one's job to report. "
        "EcoAlert turns any citizen into an environmental sensor, AI-grades the risk, "
        "and routes it to the agency that can actually act."
    ),
))


# ---------------------------------------------------------------------------
# Accessors
# ---------------------------------------------------------------------------
def get_pack(key: str | None = None) -> PromptPack:
    """Return the requested pack, the ACTIVE_PACK, or a safe default."""
    if key and key in PACKS:
        return PACKS[key]
    # Lazy import to avoid a circular import at module load time.
    from app.core.config import settings

    return PACKS.get(settings.active_pack) or PACKS["community_safety"]


def list_packs() -> list[dict[str, str]]:
    return [
        {"key": p.key, "name": p.name, "icon": p.icon, "tagline": p.tagline}
        for p in PACKS.values()
    ]
