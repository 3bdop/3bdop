"""Shared helpers for the style renderers."""
import html
import pathlib
import random

MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
SERIF = "Georgia,'Times New Roman',Times,serif"


def esc(s):
    return html.escape(str(s), quote=True)


def clip(s, n):
    s = str(s)
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def rng(seed):
    """Deterministic randomness so images only change when the data does."""
    return random.Random(str(seed))


def svg(w, h, body, title="", style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">'
            f'<title>{esc(title)}</title>'
            + (f"<style>{style}</style>" if style else "")
            + body + "</svg>\n")


def write(outdir, name, content):
    p = pathlib.Path(outdir) / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content)
    return p


def recent_weeks(data, n):
    return data["calendar"]["weeks"][-n:]


def week_totals(data, n=52):
    return [sum(d["count"] for d in w) for w in recent_weeks(data, n)]


def contact_items(data):
    """(key, label, handle) for each contact button. GitHub is left out on purpose:
    the README is already viewed on GitHub."""
    links = data["config"]["links"]
    li = links["linkedin"].rstrip("/").split("/")[-1]
    return [("linkedin", "LinkedIn", f"in/{li}"), ("email", "Email", links["email"])]
