"""Fetch everything the README styles need from GitHub (and the weather).

Writes generator/data.json. Needs GITHUB_TOKEN (or GH_TOKEN) in the environment.
"""
import base64
import datetime as dt
import json
import os
import pathlib
import urllib.request

HERE = pathlib.Path(__file__).parent
CFG = json.loads((HERE / "config.json").read_text())
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")

QUERY = """
query($login: String!) {
  user(login: $login) {
    name login bio location company followers { totalCount }
    avatarUrl(size: 240)
    contributionsCollection {
      totalCommitContributions totalPullRequestContributions
      totalIssueContributions totalPullRequestReviewContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount weekday } }
      }
    }
    pullRequests { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        name description url stargazerCount forkCount pushedAt isPrivate
        primaryLanguage { name color }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
        defaultBranchRef { target { ... on Commit {
          history(first: 15) { nodes { messageHeadline committedDate oid } }
        } } }
      }
    }
  }
}
"""


def http(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def graphql(query, variables):
    body = json.dumps({"query": query, "variables": variables}).encode()
    raw = http("https://api.github.com/graphql", body,
               {"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"})
    out = json.loads(raw)
    if "errors" in out:
        raise SystemExit(f"GraphQL error: {out['errors']}")
    return out["data"]


def streaks(days):
    best = cur = run = 0
    for d in days:
        run = run + 1 if d["count"] else 0
        best = max(best, run)
    # current streak: count back from the last day (today may still be empty)
    for d in reversed(days[:-1] if days and days[-1]["count"] == 0 else days):
        if not d["count"]:
            break
        cur += 1
    return cur, best


def weather():
    w = CFG["weather"]
    try:
        raw = http(f"https://api.open-meteo.com/v1/forecast?latitude={w['lat']}&longitude={w['lon']}"
                   "&current=temperature_2m,weather_code,is_day&timezone=auto")
        c = json.loads(raw)["current"]
        code = c["weather_code"]
        kind = ("clear" if code <= 1 else "cloudy" if code <= 3 else "fog" if code <= 48
                else "rain" if code <= 67 or 80 <= code <= 82 else "snow" if code <= 77 or code in (85, 86)
                else "storm")
        return {"city": w["city"], "temp_c": round(c["temperature_2m"]), "kind": kind,
                "is_day": bool(c["is_day"]), "time": c["time"]}
    except Exception as e:  # weather is decoration; never fail the build on it
        print("weather unavailable:", e)
        return {"city": w["city"], "temp_c": None, "kind": "clear", "is_day": True, "time": None}


def main():
    u = graphql(QUERY, {"login": CFG["username"]})["user"]
    cc = u["contributionsCollection"]
    days = [{"date": d["date"], "count": d["contributionCount"], "weekday": d["weekday"]}
            for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    weeks = [[{"date": d["date"], "count": d["contributionCount"], "weekday": d["weekday"]}
              for d in w["contributionDays"]] for w in cc["contributionCalendar"]["weeks"]]
    cur, best = streaks(days)

    skip = set(CFG.get("exclude_repos", []))
    repos_raw = [r for r in u["repositories"]["nodes"] if not r["isPrivate"]]
    stat_repos = [r for r in repos_raw if r["name"] not in skip]
    lang_size, lang_color = {}, {}
    for r in stat_repos:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            lang_size[n] = lang_size.get(n, 0) + e["size"]
            lang_color[n] = e["node"]["color"] or "#8b949e"
    total = sum(lang_size.values()) or 1
    languages = [{"name": n, "color": lang_color[n], "pct": round(100 * s / total, 1)}
                 for n, s in sorted(lang_size.items(), key=lambda kv: -kv[1])][:8]

    repos = {}
    commits = []
    for r in repos_raw:
        repos[r["name"]] = {
            "name": r["name"], "description": r["description"] or "", "url": r["url"],
            "stars": r["stargazerCount"], "forks": r["forkCount"], "pushed_at": r["pushedAt"],
            "language": (r["primaryLanguage"] or {}).get("name"),
            "language_color": (r["primaryLanguage"] or {}).get("color") or "#8b949e",
        }
        hist = (((r.get("defaultBranchRef") or {}).get("target") or {}).get("history") or {}).get("nodes") or []
        for c in (hist if r["name"] not in skip else []):
            if c["messageHeadline"].startswith("Merge "):
                continue
            commits.append({"repo": r["name"], "message": c["messageHeadline"],
                            "date": c["committedDate"], "sha": c["oid"][:7]})
    commits.sort(key=lambda c: c["date"], reverse=True)

    featured = [repos[n] for n in CFG["featured"] if n in repos]
    by_stars = sorted((r for r in repos.values() if r["name"] not in skip), key=lambda r: (r["stars"], r["pushed_at"]), reverse=True)

    avatar = http(u["avatarUrl"])
    data = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes"),
        "config": CFG,
        "user": {
            "login": u["login"], "name": CFG["name"] or u["name"], "bio": u["bio"] or "",
            "location": CFG["location"] or u["location"], "company": u["company"],
            "followers": u["followers"]["totalCount"],
            "avatar_data_uri": "data:image/jpeg;base64," + base64.b64encode(avatar).decode(),
        },
        "stats": {
            "contributions_year": cc["contributionCalendar"]["totalContributions"],
            "commits_year": cc["totalCommitContributions"],
            "prs_year": cc["totalPullRequestContributions"],
            "prs_total": u["pullRequests"]["totalCount"],
            "issues_year": cc["totalIssueContributions"],
            "reviews_year": cc["totalPullRequestReviewContributions"],
            "public_repos": len(repos_raw),
            "stars_total": sum(r["stars"] for r in repos.values()),
            "current_streak": cur, "best_streak": best,
        },
        "calendar": {"weeks": weeks},  # 53 weeks, each a list of up to 7 days (Sun=0)
        "languages": languages,          # top 8 by bytes across public repos
        "featured": featured,            # from config.json, in order
        "top_repos": by_stars[:6],
        "recent_commits": commits[:8],
        "weather": weather(),
    }
    (HERE / "data.json").write_text(json.dumps(data, indent=1))
    print("wrote", HERE / "data.json")


if __name__ == "__main__":
    main()
