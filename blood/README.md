# Dot Blood Lab · Star Delta

**0.1.0** · A small offline tool for comparing GitHub star counts.

A repository called `demo/ink` had 3 stars yesterday. Today the same name has 99. Should it lead the growth chart? In the [example](after.json) the repository ID changed. Star Delta reports two unmatched records. A renamed project with the same ID keeps its history and leads with **+3**.

## Try the example

Open the `blood` directory in a trusted checkout or in the extracted release archive. Python 3.11 or later is enough to run the reference version. All sample data is fictional.

```sh
python3 -IB compare.py before.json after.json
python3 -IB test_delta.py
```

| Repository | Before | After | Change |
| --- | ---: | ---: | --- |
| demo/old-name → demo/new-name | 4 | 7 | +3 |
| demo/map | 9 | 8 | −1 |
| demo/ink (ID 10) | — | 99 | new |
| demo/ink (ID 2) | 3 | — | missing |

In a copy of `after.json`, change the 7 to 10. The first change becomes +6. Repeat with the same files to get the same output. Reverse the two inputs to see the time check. Restore the original pair to recover.

## Run the Blood engine

The [Blood implementation](main.blood) validates the stream, joins the two snapshots, computes signed changes, orders the results and returns TSV. It needs only standard I/O. The JSON adapter normalizes identity and can check every byte of the result against the Python implementation. This mode prioritizes correctness and runs both implementations.

Tested with [Blood 0.0.30](https://github.com/anomalyco/blood/releases/tag/v0.0.30), Clang 19.1.7 and Linux x86-64. Use a verified local toolchain. Set `BLOOD_TOOLCHAIN=local` to keep the build on that version. No third-party packages are needed.

```sh
blood check --offline
blood test --offline
blood build --release --offline -o star-delta
python3 -IB test_delta.py ./star-delta
python3 -IB compare.py before.json after.json --engine ./star-delta
```

For a Blood-only comparison, pipe a normalized stream into the compiled command. The JSON adapter can prepare that stream.

```sh
python3 -IB compare.py before.json after.json --emit > pair.tsv
./star-delta < pair.tsv
```

## Compare real snapshots

Save two separate [Blood Watch](https://github.com/anomalyco/blood-watch) version 1 JSON exports at different times. Check the embedded capture time and coverage of each export. Run `python3 -IB compare.py older.json newer.json --engine ./star-delta`. Redirect standard output to a TSV file and check the exit code before consuming it. A failed comparison means discard the output and check both source files. The tool never fetches data.

- Each JSON file supplies `schemaVersion`, `capturedAt` (whole UTC seconds), `totals.repos` and `repos`. Rows carry `name` and `stars`. Use a positive integer GitHub `id` on every row whenever possible. Every supplied `createdAt` must be a valid UTC timestamp no later than capture. When both snapshots give a creation date for the same ID, the dates must agree.
- Without IDs the adapter uses lowercase names with `createdAt` when available. With names alone the result is provisional. Check transfers and reused names against GitHub. Identity modes must match. Verify any fork relationship separately.
- The native input starts with four tab-separated integers, the earlier and later UTC epoch seconds and their respective positive row counts. Each remaining line has `A` or `B`, a canonical key and the star count separated by tabs. End each line with LF. The key is opaque, 1–180 characters from `a-z0-9._/-`. Normalize IDs before supplying raw input. Counts use up to 12 decimal digits.
- The native output has four fields per row, the key, old and new counts, and the change. Paired rows come first, sorted by descending change then key. Unmatched keys follow in lexical order. Missing counts appear as a dash. “New” and “missing” describe visibility in these two snapshots. Verify creation dates separately.
- Limit each source to 64 MiB, each side to 100,000 records and the normalized stream to 16 MiB. Process only trusted, bounded local inputs. Never pass an executable from a dataset or a web page to `--engine`.

A star count measures interest. Inspect the release, license, dependencies and actual behavior before adopting a project.

## Blood Browser example

The optional [smoke test](browser_smoke.py) checks a fictional product page. Run it in a disposable environment without network access, credentials or personal files. Supply a separately verified [Blood Browser 0.1.14](https://github.com/context-dot-dev/blood-browser/releases/tag/v0.1.14) binary or an isolated wrapper.

```sh
python3 -IB browser_smoke.py ./blood-browser
```

Expect two passes of six checks. JavaScript fills in the price, a click reveals a stock count of zero and a missing discount stays null. Three invalid requests must fail. The test covers inline HTML only. It cannot establish safety or compatibility for authenticated browsing, MCP or real websites.

## Review and recovery

This independent Dot project is distributed under the repository [MIT license](../LICENSE). The compiler, browser and datasets are external and retain their own terms. This source release includes no binaries. Keep snapshots separate. Rebuild after a toolchain change, rerun both suites and compare outputs. To roll back, use the Python reference without the engine or return to the previous checkout. No service or account needs to be removed.

[Contributing](https://github.com/lifeosgit/publication-factory/blob/main/CONTRIBUTING.md) · [Report a reproducible example](https://github.com/lifeosgit/publication-factory/blob/main/FEEDBACK.md) · [Security](https://github.com/lifeosgit/publication-factory/blob/main/SECURITY.md)
