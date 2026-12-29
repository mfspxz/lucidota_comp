# Lucidota

**The work isn’t gone. It’s wearing a different name.**

Lucidota is a Relate hackathon project about recovering old software without rebuilding it from scratch. Start with a clue. Follow it to a candidate. Check what the candidate can actually do. Use what survives to discover the next piece of the system.

## What's here right now

A tiny, runnable recovery loop. The fictional archive has two candidates for timestamp normalization. One is a stub in a nice coat. One passes. Relate follows the evidence from the verified candidate to a second capability, and the demo combines the two to rebuild a chronological timeline.

This is a **synthetic fixture**, not the full archaeology engine. More of the recovery loop and the demo are showing up here real soon. The robots have found one box. There are more boxes.

## Try it

Install [Relate CLI v1.5.0](https://github.com/relatedb/relate/releases/tag/v1.5.0) and Python 3.10+. Put `relate` on your PATH, or pass `--relate /path/to/relate`.

```sh
python3 demo.py
```

You'll see `clock-demo REJECT`, `clock-shaper PASS`, an evidence-linked discovery, and a verified composition. No LLM or paid API key is needed to run this fixture.

## Local verification

The timestamp normalizer requires an explicit UTC offset (for example,
`2026-01-01T10:00:00+02:00`). Offset-less timestamps are rejected rather
than interpreted using the host machine's timezone.

```sh
python3 -m unittest discover -s tests -v
```

CI runs these pure Python fixture tests in three host timezones. These tests
do not exercise the Relate CLI or its stored graph; the full replay above
requires the pinned Relate CLI separately.

## How it uses Relate

**Mode: single file. Store: `data/lucidota.rl`.** The graph survives process exit. Judges can reopen the same saved questions, artifacts and evidence links without starting a database server. The demo opens the file read-only and uses two graph queries: discover candidates, then follow the verified candidate's evidence to the next capability.

```sh
relate info -d data/lucidota.rl --json
relate -d data/lucidota.rl --read-only --json -c 'MATCH (a:Artifact) RETURN a.id AS id ORDER BY id'
```

Rebuild the synthetic fixture into a **new** path:

```sh
relate -d data/rebuilt.rl -c "$(cat data/seed.cypher)"
python3 demo.py --store data/rebuilt.rl
```

The fixture and runner were prepared for the contest with AI assistance. This snapshot contains no imported private code, case records, credentials, or prior repository history. The runtime is Relate and Python's standard library.
