"""Generate PROMPT_PACKS.md from packs.py so the reference is always accurate.

Run:  python -m scripts.export_packs > ../PROMPT_PACKS.md
"""
from __future__ import annotations

from app.prompts.packs import PACKS


def main() -> None:
    out: list[str] = []
    out.append("# Prompt Packs — the Secret Weapon 🎭\n")
    out.append(
        "20 ready-to-use societal-problem packs. Switch the entire product "
        "(branding, AI behaviour, categories, severity, dashboard, pitch) by setting "
        "`ACTIVE_PACK=<key>` in `.env`. Source of truth: "
        "`backend/app/prompts/packs.py`.\n"
    )

    # Index table
    out.append("## Index\n")
    out.append("| # | Key | Product | Theme |")
    out.append("|---|-----|---------|-------|")
    for i, p in enumerate(PACKS.values(), 1):
        out.append(f"| {i} | `{p.key}` | {p.icon} **{p.name}** | {p.tagline} |")
    out.append("")

    # Detail per pack
    for p in PACKS.values():
        out.append(f"---\n\n## {p.icon} {p.name}  ·  `{p.key}`\n")
        out.append(f"> {p.tagline}\n")
        palette = "  ".join(f"`{k}:{v}`" for k, v in p.colors.items())
        out.append(f"**Colours:** {palette}\n")
        out.append(f"**Landing copy:** {p.landing}\n")
        out.append(f"**AI system prompt:** {p.system_prompt}\n")
        out.append("**Incident categories:** " + ", ".join(p.categories) + "\n")
        out.append("**Severity rules:**\n")
        for level in p.severity_levels:
            out.append(f"- **{level}** — {p.severity_rules.get(level, '')}")
        out.append("")
        out.append("**Dashboard metrics:** " + ", ".join(p.dashboard_metrics) + "\n")
        if p.crisis_note:
            out.append(f"**Crisis note:** {p.crisis_note}\n")
        out.append(f"**Suggested pitch:** {p.pitch}\n")

    print("\n".join(out))


if __name__ == "__main__":
    main()
