"""Demo-data generator (Python version).

Creates ~100 users, ~500 incidents (each with an AI-style analysis), plus sample
conversations — all consistent with the ACTIVE_PACK's categories/severity, so the
dashboards look impressive the moment the stack boots.

Idempotent: re-running is a no-op once the demo admin exists.

Run:  python -m scripts.seed
"""
from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.analysis import Analysis
from app.models.chat_message import ChatMessage
from app.models.conversation import Conversation
from app.models.incident import Incident
from app.models.user import User
from app.prompts.packs import get_pack

random.seed(200)

FIRST = [
    "Aisha", "Liam", "Noah", "Priya", "Mia", "Kofi", "Sofia", "Wei", "Aria",
    "Diego", "Yara", "Omar", "Lena", "Ravi", "Zoe", "Hassan", "Nina", "Tomas",
    "Grace", "Ibrahim", "Maya", "Chen", "Fatima", "Lucas", "Amara", "Sven",
    "Isabella", "Tariq", "Elena", "Jamal",
]
LAST = [
    "Okafor", "Smith", "Patel", "Garcia", "Nguyen", "Mensah", "Rossi", "Khan",
    "Johnson", "Mwangi", "Silva", "Haddad", "Kowalski", "Sharma", "Andersson",
    "Costa", "Ali", "Park", "Dubois", "Santos", "Ahmed", "Lopez", "Ivanov",
    "Cohen", "Brown",
]
PLACES = [
    "Maple Street", "Riverside Park", "Central Market", "Station Road",
    "Hillview Estate", "Oak Avenue", "the bus terminal", "Lakeside Drive",
    "the community centre", "Sunrise Apartments", "Green Valley", "Harbour Lane",
    "the high school", "Unity Square", "North Bridge",
]
CITIES = [
    (-33.918, 18.423), (40.713, -74.006), (51.507, -0.128), (1.352, 103.820),
    (-26.204, 28.047), (28.613, 77.209), (-23.551, -46.633), (6.524, 3.379),
]
DETAIL = [
    "and several people seemed concerned",
    "during the early evening",
    "that has been ongoing for a few days",
    "reported by multiple residents",
    "with no responders on scene yet",
    "that appears to be getting worse",
    "noticed during the morning commute",
]
SUMMARY_TAIL = [
    "Recommend follow-up by the assigned team.",
    "Reporter requested an update once reviewed.",
    "No injuries reported at the time of submission.",
    "Situation is being monitored for escalation.",
    "Additional context may be required from the reporter.",
]
ACTION_POOL = [
    "Acknowledge the report to the reporter",
    "Assign to the relevant responder",
    "Gather additional details and evidence",
    "Notify the appropriate local authority",
    "Schedule a site/welfare check",
    "Log for pattern and hotspot analysis",
    "Share relevant support resources",
]

STATUS_WEIGHTS = [
    ("open", 0.30), ("triaged", 0.15), ("in_progress", 0.15),
    ("resolved", 0.30), ("closed", 0.10),
]
SEVERITY_WEIGHTS = [("low", 0.35), ("medium", 0.35), ("high", 0.22), ("critical", 0.08)]


def _weighted(pairs: list[tuple[str, float]]) -> str:
    r, acc = random.random(), 0.0
    for value, weight in pairs:
        acc += weight
        if r <= acc:
            return value
    return pairs[-1][0]


def _rand_dt(days_back: int = 60) -> datetime:
    now = datetime.now(timezone.utc)
    delta = timedelta(
        days=random.randint(0, days_back),
        hours=random.randint(0, 23),
        minutes=random.randint(0, 59),
    )
    return now - delta


def _actions_for(severity: str) -> list[str]:
    first = {
        "critical": "Escalate immediately to emergency responders",
        "high": "Prioritise review within the next few hours",
        "medium": "Review within 24-48 hours",
        "low": "Add to the routine queue",
    }.get(severity, "Review and triage")
    return [first, *random.sample(ACTION_POOL, k=3)]


def run() -> None:
    db = SessionLocal()
    try:
        if db.query(User).filter(User.email == "admin@status200.dev").first():
            print("==> Demo data already present — skipping seed.")
            return

        pack = get_pack()
        categories = pack.categories
        severities = [s for s in pack.severity_levels] or ["low", "medium", "high", "critical"]
        print(f"==> Seeding demo data for pack '{pack.key}' ({pack.name}) ...")

        # ---- users ----
        users: list[User] = []
        admin = User(
            email="admin@status200.dev",
            full_name="Demo Admin",
            hashed_password=hash_password("admin123"),
            role="admin",
        )
        db.add(admin)
        users.append(admin)

        used_emails = {"admin@status200.dev"}
        for i in range(100):
            fn, ln = random.choice(FIRST), random.choice(LAST)
            email = f"{fn.lower()}.{ln.lower()}{i+1}@status200.dev"
            if email in used_emails:
                email = f"user{i+1}@status200.dev"
            used_emails.add(email)
            role = "responder" if i < 8 else "user"
            u = User(
                email=email,
                full_name=f"{fn} {ln}",
                hashed_password=hash_password("demo12345"),
                role=role,
                created_at=_rand_dt(90),
            )
            db.add(u)
            users.append(u)
        db.commit()

        # ---- incidents (+ analyses) ----
        for n in range(500):
            category = random.choice(categories)
            severity = _weighted([(s, w) for s, w in SEVERITY_WEIGHTS if s in severities] or
                                 [(severities[0], 1.0)])
            if severity not in severities:
                severity = random.choice(severities)
            status = _weighted(STATUS_WEIGHTS)
            created = _rand_dt(60)
            place = random.choice(PLACES)
            lat, lng = random.choice(CITIES)
            anon = random.random() < 0.15
            reporter = random.choice(users)

            inc = Incident(
                reporter_id=None if anon else reporter.id,
                title=f"{category} reported near {place}",
                description=(
                    f"A community member reported a {category.lower()} issue near "
                    f"{place} {random.choice(DETAIL)}."
                ),
                category=category,
                severity=severity,
                status=status,
                location=place,
                latitude=round(lat + random.uniform(-0.05, 0.05), 5),
                longitude=round(lng + random.uniform(-0.05, 0.05), 5),
                is_anonymous=anon,
                created_at=created,
                updated_at=created,
            )
            inc.analysis = Analysis(
                category=category,
                severity=severity,
                confidence=round(random.uniform(0.7, 0.97), 2),
                summary=(
                    f"Automated triage classified this as '{category}' with {severity} "
                    f"severity. {random.choice(SUMMARY_TAIL)}"
                ),
                recommended_actions=_actions_for(severity),
                provider="seed",
                model="seed-generator",
                created_at=created,
            )
            db.add(inc)
            if n % 100 == 99:
                db.commit()
        db.commit()

        # ---- sample conversations ----
        starters = [
            "Hi, I'm not sure if what I'm experiencing counts as something to report.",
            "What should I do if I see this happening again?",
            "Can you help me understand how serious this situation is?",
            "I'd like some advice on staying safe.",
        ]
        for u in random.sample(users, 15):
            convo = Conversation(
                user_id=u.id,
                title="Getting help",
                kind="assistant",
                created_at=_rand_dt(20),
            )
            q = random.choice(starters)
            convo.messages = [
                ChatMessage(role="user", content=q),
                ChatMessage(
                    role="assistant",
                    content=(
                        "Thank you for reaching out — you've taken a good first step. "
                        "Could you share a little more about what happened, and whether "
                        "anyone is in immediate danger? I'll help you figure out the "
                        "safest next step."
                    ),
                ),
            ]
            db.add(convo)
        db.commit()

        print(
            f"==> Seed complete: {len(users)} users, 500 incidents + analyses, "
            f"15 conversations. Admin login: admin@status200.dev / admin123"
        )
    except Exception as exc:  # noqa: BLE001
        db.rollback()
        print(f"!! Seed error: {exc}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    run()
