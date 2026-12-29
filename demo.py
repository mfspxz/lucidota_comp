"""Replay the synthetic recovery fixture against a persistent Relate store."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
CANDIDATES = """
MATCH (:Question {id:'restore-timeline'})-[:NEEDS]->(:Capability)-[:CANDIDATE]->(a:Artifact)
RETURN a.id AS id ORDER BY id
"""
FOLLOW = """
MATCH (a:Artifact)-[:DOCUMENTED_BY]->(e:Evidence)-[:POINTS_TO]->(b:Artifact)
MATCH (c:Capability)-[:CANDIDATE]->(b)
WHERE a.id = $artifact
RETURN e.id AS evidence, b.id AS artifact, c.id AS capability ORDER BY b.id
"""


def query(relate, store, cypher, **params):
    cmd = [relate, "--no-agent-mode", "-d", str(store), "--read-only", "--json"]
    for name, value in params.items():
        cmd.extend(["--param", f"{name}={json.dumps(value)}"])
    result = subprocess.run([*cmd, "-c", cypher], check=True, capture_output=True,
                            text=True, timeout=20)
    return json.loads(result.stdout)["data"]


def clock_shaper(value):
    parsed = datetime.fromisoformat(value)
    if parsed.utcoffset() is None:
        raise ValueError("timestamp requires an explicit UTC offset")
    return parsed.astimezone(timezone.utc).isoformat()


def clock_demo_stub(value):
    return value


def chronological_join(rows, normalize):
    return sorted(((normalize(value), label) for value, label in rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--relate", default="relate")
    parser.add_argument("--store", type=Path, default=ROOT / "data" / "lucidota.rl")
    args = parser.parse_args()

    # The graph selects fixture IDs. Only local, allowlisted functions can run.
    allowed = {"clock-shaper": clock_shaper, "clock-demo": clock_demo_stub}
    known_input = "2026-01-01T10:00:00+02:00"
    expected = "2026-01-01T08:00:00+00:00"
    accepted = []
    for row in query(args.relate, args.store, CANDIDATES):
        candidate = row["id"]
        verify = allowed.get(candidate)
        ok = verify is not None and verify(known_input) == expected
        print(f"pass 1: {candidate} {'PASS' if ok else 'REJECT'}")
        if ok:
            accepted.append(candidate)
    if accepted != ["clock-shaper"]:
        raise SystemExit(f"Unexpected verified fixture candidates: {accepted}")
    links = query(args.relate, args.store, FOLLOW, artifact=accepted[0])
    if links != [{"evidence": "archive-note-1", "artifact": "timeline-join",
                  "capability": "join-timeline"}]:
        raise SystemExit(f"Unexpected follow-on evidence: {links}")
    if query(args.relate, args.store, FOLLOW, artifact="clock-demo"):
        raise SystemExit("Rejected candidate unexpectedly provides a discovery link")
    print(f"pass 2: {links[0]['evidence']} points to {links[0]['artifact']}")
    events = [("2026-01-01T09:00:00+00:00", "second"), (known_input, "first")]
    joined = chronological_join(events, allowed[accepted[0]])
    if joined != [(expected, "first"), ("2026-01-01T09:00:00+00:00", "second")]:
        raise SystemExit(f"Composition verification failed: {joined}")
    print("composition: normalize timestamps + join timeline PASS")
    for timestamp, label in joined:
        print(f"  {timestamp} {label}")


if __name__ == "__main__":
    main()
