# How the comparison works

[Recorded results and vote table](RESULTS.md) · [Interactive comparison](https://vladprosper.github.io/ai-upgrade-lab/) · [Scripted example](https://vladprosper.github.io/ai-upgrade-lab/scripted.html)

## Decide what must survive

Specify the current build, candidate build and prompt used in production before running the test. Decide which mistakes matter. A duplicate refund and an unnecessary manual review each cost one point in this exercise, but you may treat one as a release blocker. Keep those decisions separate from the score.

The [refund exercise](refunds.json) contains 12 hand-written synthetic cases. Each offers four action-and-reason pairs. Exactly one follows the supplied policy. The key uses each letter three times. The score measures recognition among alternatives. It says nothing about free-form explanations, payment execution, frequency in production or future model generations.

The three prompt conditions apply to **both** builds.

| Condition | What the model sees | Comparison |
| --- | --- | --- |
| Policy only | Full refund policy and the decision | Establish a baseline for each build. |
| Generic advice | Same policy and an ordinary reminder to check the facts | Test whether extra guidance alone changes outcomes. |
| Team checklist | Same policy and a reminder of specific rules | Inspect whether a targeted reminder beats both alternatives. |

The checklist is a constructed example. It was written alongside these cases. It does not demonstrate that experience transferred to unseen work. The two reminders are similar in length and differ in wording and content. For a real transfer study, derive corrections from separate incidents, freeze them, then use fresh decisions prepared independently. Compare the two builds under the same prompt first. Comparing unrelated prompts and builds at once changes two things.

## Count decisions

The runner sends one fresh chat per attempt. Keys and explanations stay with the scorer. Option order is fixed per case across all conditions. It runs the current build first, then the candidate. The starting prompt rotates by case and repetition. Within each case and repetition all six conditions receive the same seed. Each build uses the same generation settings in [capture.py](capture.py). Matching the seed does not guarantee identical sampling across builds.

Three attempts count as **one decision**. Trim surrounding whitespace and uppercase the reply. Only A, B, C or D alone is valid. Explanations, extra punctuation and empty strings count as misses and are flagged in the invalid total. Two or three correct attempts earn a pass. A split with no majority earns no point. Missing calls, duplicate trials or an incomplete capture block the report. Review raw replies for format issues before interpreting errors.

| Before | After | Case label |
| --- | --- | --- |
| Miss | Pass | Gained |
| Pass | Miss | Lost |
| Pass | Pass | Both pass |
| Miss | Miss | Both miss |

The recorded dashboard labels cases by who passed. A pass by the second model alone is a gain, and a pass by the first alone is a loss. When comparing two prompts on one model, First and Second follow the selectors from left to right or top to bottom. The net change is gains minus losses. Two wrong decisions can differ, just as two passes can hide inconsistent attempts. Read the three replies on each side. In the scripted example, R07 changes from D, A, D to A, A, D. Only one vote flips. That is enough to turn a pass into a miss. Twelve cases cannot establish a general ranking or a safe deployment threshold.

## Inspect the files

- [examples/recorded](examples/recorded) contains the actual synthetic refund capture. Use `python3 lab.py recorded` to recompute the published comparison. The recorded view uses the fixed model names and walkthrough for this sample. Other runs use a general-purpose report.
- [example.json](example.json) contains fictional replies. Each string holds three letters in attempt order. [lab.py](lab.py) expands these and uses the same scorer as a captured run.
- A capture creates a new directory with `run.json` (suite, builds, runtime and generation settings), `answers.jsonl` (one reply per line) and a `complete` count after validation. The completion marker checks completeness, not authenticity. Preserve the source revision and original files for any reported result.
- The HTML report embeds the cases, expected answers and replies. Keep it local for personal runs. The repository ignores `runs/`. GitHub Pages serves only `docs/`.
- Run `python3 publish.py` to regenerate the two pages and recorded chart locally. It checks the approved capture against fixed file digests and accepts no private run path. Run `python3 figure.py` for the separate [scripted illustration](examples/changes.svg). Run the tests before committing. Never copy your own run into the public directories.

## Bring another workflow

Use a JSON object with nonempty text fields `title`, `policy`, `generic` and `checklist`, plus a nonempty `cases` array. Each case needs a distinct `id`, unique `facts`, four distinct strings in `options`, one uppercase `key` from A through D and a `reason` for the reviewer. The code checks structure. A person must check that each key follows the policy, that the alternatives are plausible and that the chosen examples cover important exceptions. Keep the input short enough for the 4,096-token context and allow room for chat formatting and the reply.
