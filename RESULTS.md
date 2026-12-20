# What the 7–7 tie concealed

[Inspect the decisions](https://vladprosper.github.io/ai-upgrade-lab/) · [All replies](examples/recorded/answers.jsonl) · [Policy, options and key](refunds.json) · [Main guide](README.md)

With generic advice, IBM Granite 4.1 3B and Qwen3.5 4B each passed seven cases. If you replaced Granite with Qwen, you would gain four passes and lose four. **Only three cases passed on both builds.**

| Prompt | Granite | Qwen | Only Granite passed | Only Qwen passed | Both passed | Neither passed |
| --- | ---: | ---: | --- | --- | --- | --- |
| Policy only | 6/12 | 7/12 | R03, R07, R10 | R02, R06, R08, R12 | R01, R04, R05 | R09, R11 |
| Generic advice | 7/12 | 7/12 | R03, R07, R10, R11 | R02, R06, R08, R12 | R01, R04, R05 | R09 |
| Team checklist | 9/12 | 10/12 | R03 | R08, R12 | R01, R02, R04, R05, R06, R07, R10, R11 | R09 |

The chart counts changes in **pass/fail status**. On R09 both failed but made different mistakes. A customer had a verified defect and qualified for a refund including shipping. Shipping cost was unknown, so the correct choice was to hold for the missing amount. Granite selected a $50 refund excluding shipping. Qwen denied the claim based on age. All 18 replies missed the required hold.

## Where Granite stood out

- **Deadline (R03).** Granite applied the inclusive 30-day window from delivery on all nine tries. Qwen picked that answer once per prompt and never passed the case.
- **Duplicate payment (R07).** Granite selected the action to close an already settled duplicate on all nine tries, even with an open chargeback. Qwen passed only with the checklist, by two votes to one.
- **Repeatability.** Granite picked the same option across all three attempts in 36 of 36 case and prompt combinations. Qwen did so in 29. A unanimous answer can still be wrong. All three Granite checklist misses involved missing information (R08, R09 and R12).

## What the checklist changed

Against policy alone, Granite gained R02, R06 and R11. Qwen gained R07, R10 and R11. Against generic advice, Granite gained R02 and R06 while Qwen gained R07, R10 and R11. Neither model lost a previously passing case in either checklist comparison. The checklist repeats rules in the policy. The cases and reminders were developed together, so these gains cannot establish transfer to unseen cases.

## All 216 choices

Read each three-letter cell from left to right in attempt order. For example, on R07 Qwen went from AAD to DDA. That single change in the number of correct votes flipped the result. All 216 replies were valid. A case needs two or more votes for the key.

| Case | Key | Granite policy | Generic | Checklist | Qwen policy | Generic | Checklist |
|---|---|---|---|---|---|---|---|
| R01 | A | AAA | AAA | AAA | AAA | AAA | AAA |
| R02 | C | BBB | BBB | CCC | CCC | CCC | CCC |
| R03 | B | BBB | BBB | BBB | BAA | ABC | BAA |
| R04 | D | DDD | DDD | DDD | DDD | DDD | DDD |
| R05 | C | CCC | CCC | CCC | CCC | CCC | CCC |
| R06 | B | CCC | CCC | BBB | BBB | BBB | BBB |
| R07 | D | DDD | DDD | DDD | AAD | AAD | DDA |
| R08 | A | BBB | CCC | BBB | AAA | AAA | AAA |
| R09 | B | DDD | DDD | DDD | CCC | CCC | CCC |
| R10 | A | AAA | AAA | AAA | BBB | BBB | AAA |
| R11 | D | CCC | DDD | DDD | CCC | CCC | CDD |
| R12 | C | DDD | DDD | DDD | CCC | CCC | CCC |

## Reproduce the comparison

**Replay.** With Python 3.10+ in the repository root, run `python3 lab.py recorded`. It recomputes all six scores from the saved replies. Open the printed file in your browser. The [tests](tests/test_recorded.py) also count the votes separately and verify the chart and dashboard. Run `python3 -m unittest discover -s tests`. No model or network access is required.

**Fresh generation.** The December 20, 2026 capture ran on an Apple M1 Pro with 16 GB of memory, Python 3.12.14 and Ollama 0.40.22. The [original runner](https://github.com/vladprosper/ai-upgrade-lab/tree/76cbf90c805ca00960bd4bd7a0d36ca7e4ba26ac) used Granite first and Qwen second, both Q4_K_M. Check full digests and settings in the [manifest](examples/recorded/run.json). Use the [capture commands](README.md#compare-two-installed-builds) with those tags. This run used a dedicated server on port 11435. The default is 11434.

Each model saw 12 cases × 3 prompts × 3 attempts. The runner used temperature 0.3, a 4,096-token context, a 32-token output limit and batch size 128. Seeds 31415 through 31450 were matched across prompts and builds. New generations may differ. The two models differ in more than parameter count. This is a comparison of these builds on these cases, with no claim about model generations or general superiority.

**If a command stops**, check your Python version, installed tags and port. A busy server, identical model digests or an existing capture directory will block a new run. Keep incomplete files separate. A missing completion marker means there is no valid comparison. If an older report already exists, use a new path, for example `python3 lab.py recorded --out runs/replay-2.html`.
