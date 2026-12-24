# Claim format

## The tag in markdown

A claim tag is an HTML comment placed directly after the number it covers, with no space between them.

```markdown
Waiting 500 ms moved the taker's shortfall by 0.0040 bps<!--c:taker.dS500--> on the dev day.
```

GitHub renders this as plain text with the comment hidden. The checker reads the number before the tag (sign, digits, thousands commas, decimal point, and an optional `%`) and the claim id inside it. One short unit word may sit between the number and the tag, as `bps` does above. Anything else in between and the tag fails with no number found.

The word `negative` right before the number counts as its sign, since the notes write negative 0.0034 and not a minus sign. A number with both the word and a sign fails.

Tags inside fenced code blocks or inline code are not read, so the format can be shown in docs without becoming a claim. A comment that starts like a tag but is not exactly `<!--c:id-->` fails as malformed.

Claim ids use letters, digits, dots and underscores, and must be unique within a proposal. A good id says where the number comes from, for example `taker.dS500` or `passive.front.fill500`.

One number gets one tag. If the same number appears in two places, both carry the same tag.

## The entry in claims.yaml

Each proposal folder holds one `claims.yaml`. Every key is a claim id.

```yaml
taker.dS500:
  file: results/taker/taker_dev_2026-09-01.json
  path: primary_tie_after.by_delay.500.mean_dS_bps
  value: 0.0040
  tol: 0.00005
  unit: bps
```

| Field | Meaning |
|---|---|
| `file` | Results file, relative to the proposal folder. JSON for now. |
| `path` | Dotted path to the field. Each part is a dict key, or a list index written as a number. A key that contains dots goes in square brackets, so `quantiles.[0.5]` reads the key `0.5`. |
| `value` | The number as I state it in prose. |
| `tol` | How far the field in the file may sit from `value` and still pass. |
| `unit` | Optional. Shown in the report, not compared. |
| `scale` | Optional. Multiplies the field before comparing, for a share stored as 0.031 and written as 3.1%. Default 1. |

## When a claim passes

All three must hold.

1. The file exists and the path resolves to a number.
2. `abs(field * scale - value) <= tol`. A field exactly on the edge passes, so a stored 0.6455 written as 0.646 with tol 0.0005 is fine even though binary floats land a hair past it.
3. The number printed before each tag equals `value` once `value` is rounded to the number of decimals printed. A printed `%` is part of the text and is not converted.

## Example of a failure

If the results file is rerun and the field becomes 0.0061, the claim above fails on rule 2 and the report names the claim, the file, the field, the stored value and the new one. If the prose says 0.0041 while `value` is 0.0040, it fails on rule 3. Either way the command exits with code 1.

## Numbers with no tag

The check reads README.md, LAB_NOTEBOOK.md and FINAL_REPORT.md at the top of the proposal folder, plus README.md in any subfolder that isn't hidden, and lists every number that has no tag after it. It skips the same code blocks and inline code as the tag scan, plus blockquotes, text in double quotes, link targets, URLs, DOIs, arXiv ids, ISO dates, dates with a month name, clock times, four digit years, integers with a leading zero, ordered list markers, and numbers glued to letters, underscores, slashes or hyphens. Numbers right after Table, Figure, Section, page, Step, Appendix, Proposition, Lemma, seed and a few similar words are skipped too.

Two marks clear a number by hand. Neither is a claim and neither is checked against a file.

```markdown
Their taker fee was 1.7 bps<!--cite--> (Table 1).
The order waits 500 ms<!--nc--> before it is sent.
```

A proposal can also keep `claimcheck_ignore.txt` next to its `claims.yaml`. Each line is a phrase, matched exactly and only as a whole (the phrase `1 ms` does not match inside `0.1 ms` or `21 ms`), and numbers inside it are not listed.

```text
# design settings, not results
500 ms
10 level
```

These are warnings. They never change the exit code.

## Sources

The check reads the proposal's `LITERATURE_REVIEW.md`. With no such file the source checks are skipped and the report says so.

Reading depth: Any table whose header has a column named `Read at`, `Reading depth` or `Depth` is a list of sources. Each row's depth cell must contain `full text`, `abstract` or `listing`. Words around it are fine, and the first of the three in the cell is the depth reported. An empty cell, or one like `skimmed`, fails. A review with no such table fails.

```markdown
| Work | What it shows | Read at |
|---|---|---|
| Lee & Park (2020), *Queues* | Queue position matters | full text, appendix not read |
```

Unverified: A heading with the word Unverified in it starts the list of works I have not opened. It runs until the next heading at the same level or higher. Each bullet must start with the authors and a year in brackets, as in `Smith & Jones (2019), *Title*`, so the check can take the first author's surname and the year. A bullet it can't read that way fails rather than being skipped. A review with no Unverified heading fails; an empty list under the heading is fine.

```markdown
## Unverified
- Smith & Jones (2019), *Implementation shortfall*, Journal C.
```

Every markdown file in the proposal is then searched for each unverified work, apart from the Unverified list itself, INTEGRITY_LOG.md, code, and anything under `data/` or a dot folder. A hit is the surname as a whole word with the year after it on the same line, at most 60 characters on. `Smith (2019)`, `Smith 2019`, `Smith, 2019` and `Smith et al. (2019)` all count. A hit fails unless `<!--unread-->` comes right after it, which marks a mention for context.

```markdown
The benchmark goes back to Smith (2019)<!--unread-->, which I have not read yet.
```

A work that has a row in a depth table and also sits on the Unverified list fails, since it can't be both.

What this can't catch: A mention by surname alone, a work cited under a second author's name, or a depth that is written down but not true.

## Preregistration order

The check reads the proposal's `PREREGISTRATION.md` and the git history of the repo it sits in. With no such file the check is skipped and the report says so. A preregistration that exists but has never been committed fails.

Test day results: Files under `results/` in the proposal folder whose path holds one of the test dates. The dates are every ISO date on a table row whose first cell is `Test` or `Test days`.

```markdown
| Role | Data | Days |
|---|---|---|
| Dev | Same files | 2026-09-01 |
| Test | Same files | 2026-10-01 and 2026-11-01 |
```

Files the table can't name go in `claimcheck_tests.txt` next to the preregistration, one glob per line, relative to the proposal folder. Lines starting with `#` are comments. Files git ignores are never counted.

```text
# breadth days, run after the registered tests
results/breadth/*.json
```

Order: The commit that first added PREREGISTRATION.md must be a strict ancestor of the commit that first added each test day results file. The same commit fails. A results file that is in the folder but not committed passes as long as the preregistration is committed.

Edits after the lock: The lock is the first commit that brings in a test day result, or the working tree when the only results are uncommitted. Every line added, changed or removed in PREREGISTRATION.md from the lock on, in commits and in the working tree, must sit under a heading containing the word Deviations, at any depth below it. For a removed line that means where it sat before the change. Renaming a heading to start a Deviations section fails on the old heading line. When the order check already fails, edits are not listed, since the whole file came after the results.

What this can't catch: It reads commit order, so a rewritten history can fool it. A results file is dated by the first commit at its current path, so a rename resets the date. A test day that was looked at but whose results never reached the folder leaves no trace here.

## Provenance

A results file can say what it was made from. The stamp is a top level `provenance` object in the results JSON.

```json
{
  "mean_dS_bps": 0.0040,
  "provenance": {
    "code_commit": "44da1a2",
    "inputs": [
      {"file": "binance_swap-BTCUSDT-2026-12-09.txt.zst", "md5": "f5da0e3719cb5a2fb71b97ed5caa3790"},
      {"file": "BTCUSDT2026-09-01.csv.gz", "sha256": "a321d10b...", "manifest": "../01b-signal-cost-confirm/data/MANIFEST.md"}
    ]
  }
}
```

| Field | Meaning |
|---|---|
| `code_commit` | The commit the code was at when it wrote the file, short or full. `<sha>+changes` means the code had uncommitted edits, and the report warns. |
| `inputs` | One entry per data file the run read. An empty list is fine for a run that read no data. |
| `file` | The data file's name, for the report. |
| `sha256`, `md5` | Its hash. At least one, and every one given is checked. |
| `manifest` | Optional. The manifest to look in, relative to the proposal folder. Default `data/MANIFEST.md`. It has to be a file named `MANIFEST.md`. |
| `outputs` | Optional. Files the run wrote beside this one that can't hold a stamp of their own, each as `{"file": ..., "sha256": ...}`. |

Every JSON file under a folder named `results` anywhere in the proposal is read, apart from hidden folders and files git ignores. A stamped file is followed back through its whole history, renames included, and each version that changed its bytes is checked with the commit that brought it in. An uncommitted change counts as one more version, made now. For each stamped version, all four must hold.

1. Every input hash appears in the manifest as a whole hash, not as part of a longer one, on a line that also names the input's file. The name is the last part of `file`, matched whole, so `day1.zst` doesn't match inside `xday1.zst.bak`. Case doesn't matter for the hash. The line can be a table row or a note below it, so a private file that is never published only needs its name and hash written down together.
2. That line is in use. It fails when the line itself says rejected, superseded, withdrawn, retracted, void, invalid, discarded, obsolete, struck or do not use, when the hash or name is struck through with `~~`, or when it sits under a heading with one of those words, at any depth below it.
3. The first commit whose manifest holds such a line is a strict ancestor of the version's commit. The same commit fails. The manifest is read as it was at each commit, so a row that only came to name the file, or only left a rejected section, after the results is dated by that later change. For an uncommitted version the line only has to be committed.
4. `code_commit` is in the repository and is the version's commit or an ancestor of it. For an uncommitted version it has to be an ancestor of HEAD.

Between versions the stamp is compared with the last stamp the file carried. A version whose values (everything but the stamp) differ from the last stamped version, but whose stamp is the same, fails. A rerun has to write a new stamp, and that new stamp is checked against its own commit, so a manifest row added after the first results but before the rerun is fine. A version that only changes layout, with the same values and the same stamp, passes. A stamp that fails in an old version stays a failure, since the file really was committed that way.

The data files themselves are never opened. The check only reads the manifest, the results JSON and git history.

Strict mode: A results file with no stamp is a warning. A proposal that wants stamps everywhere keeps `claimcheck_provenance.txt` next to its `claims.yaml`, one glob per line relative to the proposal folder, and any results file matching a line fails when it has no stamp, now or in any earlier version. A JSON file matching a line is read even when it sits outside a `results` folder. `results/*` covers the whole results folder. Lines starting with `#` are comments.

```text
# everything from the forward days on
results/test/*
```

A file matching a strict line that isn't JSON, like a cached table in `.npz`, can't carry a stamp. Its first version passes as it is. Every later version, committed or not, needs a results JSON in the same folder that changed in the same commit and whose stamp lists the new file's sha256 under `outputs`. With no such sibling, any change to its bytes fails.

What this can't catch: A hash in the manifest says I wrote it down before the results, not that the file I hashed is the file I bought, or that the run really read the file the stamp names. The stamp is written by my own code, so a changed file with a new stamp pointing at newer code passes even if that code never ran. Commit times and fetch dates are mine, so this catches my own slips (a result made from a file I never logged, a manifest row filled in afterwards, numbers edited by hand under an old stamp) and proves nothing to someone who doesn't trust the history. A results file is followed back through renames as long as git still sees one, so a file deleted and written fresh under a new name starts over. Changes made only in a merge commit are not read as versions. The first version of a file that can't hold a stamp is taken as it is. A manifest line that marks itself out of use with a word not on the list above still counts.
