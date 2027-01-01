# AI Upgrade Lab

An AI model can match the one it replaces and still introduce new refund errors. I gave IBM Granite 4.1 3B and Qwen3.5 4B the same 12 fictional refund cases. With the same generic advice, **both passed 7/12**. Switching from Granite to Qwen would change eight case outcomes in this test: four failures become passes and four passes become failures. A case passes when at least two of three replies are correct.

This lab lets you compare the decisions and inspect the effect of a team checklist. Explore the recorded exercise without installing a model or making new model calls.

[**Explore the recorded comparison →**](https://vladprosper.github.io/ai-upgrade-lab/) · [Read the results](RESULTS.md) · [Download the offline kit](https://github.com/vladprosper/ai-upgrade-lab/archive/refs/heads/main.zip)

[![With generic advice, Granite alone passed R03, R07, R10 and R11. Qwen alone passed R02, R06, R08 and R12. Three cases passed on both and one on neither.](examples/recorded.svg)](https://vladprosper.github.io/ai-upgrade-lab/)

## Two refund decisions that change

For an ordinary return, the policy allows a refund of the unused item within 30 days of delivery, including day 30. If the delivery date is missing, the reviewer must hold the request until eligibility can be checked.

| Fictional claim | Correct action | Granite | Qwen |
| --- | --- | --- | --- |
| $44 unused keyboard; ordered 39 days ago, delivered 30 days ago (R03) | Refund $44 | 3/3 correct | 1/3 correct |
| A $115 unused coat with no delivery date (R08) | Hold for the missing date | 0/3 correct | 3/3 correct |

Under the same generic advice, Qwen correctly holds the coat refund while Granite recommends paying $115 without confirming eligibility. On the keyboard, Qwen misses a legitimate refund in two of three attempts. The returns team needs to know whether existing controls would catch both errors.

Open the [recorded comparison](https://vladprosper.github.io/ai-upgrade-lab/) and select **R03**, then **R08**. On **R09**, both models fail: Granite recommends refunding the defective toaster without its shipping charge, while Qwen denies the claim altogether. The policy calls for a hold until the missing shipping amount is known.

## Does a checklist change the comparison?

| Recorded passes | Policy only | Generic advice | Team checklist |
| --- | ---: | ---: | ---: |
| IBM Granite 4.1 3B | 6/12 | 7/12 | **9/12** |
| Qwen3.5 4B | 7/12 | 7/12 | **10/12** |

Select **Granite before & after**, then **Qwen before & after**. Compared with policy alone, the checklist added three passes for each model, but only one of the improved cases overlapped. For a real rollout, identify errors that would block an upgrade before comparing totals.

Each fictional case offers four actions with reasons. The 216 replies come from two specific builds on one Mac. Because the cases and reminders were written together, the results do not establish whether the checklist helps on unfamiliar work. The exercise tests recognition among alternatives, not free-form reasoning, real refund execution or readiness for deployment.

## Choose a starting point

| I want to… | Start here |
| --- | --- |
| Inspect the real model replies | [Open the dashboard](https://vladprosper.github.io/ai-upgrade-lab/). No installation or model calls. |
| Check the evidence | [Review all 216 replies](examples/recorded/answers.jsonl), the [run manifest](examples/recorded/run.json) and [scoring method](METHOD.md). |
| Teach a simpler example | [Open the scripted 9/12 tie](https://vladprosper.github.io/ai-upgrade-lab/scripted.html). I wrote those replies to illustrate a trade-off. |
| Choose among several local models | [Local AI Benchmark](https://github.com/vladprosper/local-ai-benchmark) compares five on accuracy, citation support, format and speed. |

## Run offline

Download and extract the ZIP. Open `docs/index.html` for the recorded results or `docs/scripted.html` for the fictional example. Both work without a server.

To rescore the saved model replies, run these commands in the extracted folder with Python 3.10 or newer. Only the standard library is needed.

```sh
python3 --version
python3 lab.py recorded
python3 -m unittest discover -s tests -v
```

Open `runs/recorded.html`. Expect Granite 6/12, 7/12 and 9/12, followed by Qwen 7/12, 7/12 and 10/12, with zero invalid responses. Use `python3 lab.py demo` for the separate scripted example. [Reproduction details and troubleshooting](RESULTS.md#reproduce-the-comparison)

## Compare two installed builds

Use an idle, dedicated local Ollama server with two installed builds that accept chat requests with thinking disabled. Check the exact model tags first. Choose two builds you already know run comfortably on your machine, including the 4,096-token context. The tags below illustrate the syntax.

**On a memory-limited Mac**, start with smaller builds. Loading a larger model can exhaust available memory even when you run one model at a time. The runner checks for an idle server but does not monitor memory pressure or swap. Monitor the first run and stop if the machine is under pressure. An interrupted run produces no comparison.

```sh
ollama list
python3 capture.py granite4.1:3b qwen3.5:4b-q4_K_M --out runs/first
python3 lab.py runs/first
```

The first tag is Current and the second is Candidate. These labels specify display order. Both models were available at the time of the test. For a server on a different port, add `--port 11435` to the capture command and use your actual port. The default is 11434 on 127.0.0.1.

The runner sends 216 local requests for decisions, one build at a time. It asks the server to unload each selected model after use. It never installs a model. Allow enough memory for the larger build. If a capture stops, keep its partial files and use a fresh output directory for a new run. Only complete captures can produce a comparison.

Open `runs/first/report.html`. Running `python3 lab.py runs/first` again rescores saved replies without calling Ollama. Fresh generation can differ even with matched seeds. Keep local reports and logs private. The public site serves only the reviewed recording and the scripted example.

## Adapt the exercise

Copy [refunds.json](refunds.json) into a private directory, write your own synthetic decisions and pass the copy to `capture.py` with `--suite path/to/suite.json`. Have a second reader check each key against the shared policy. Include cases where a familiar correction would be wrong. Decide which errors would block an upgrade before examining the results.

## Related research

[Do AI Corrections Transfer?](https://doi.org/10.5281/zenodo.25528292) is a separate working paper that tests whether reminders developed from prior problems help on fresh tasks. It addresses a different question from this lab, which compares decisions that change between builds on the same cases.

[Method, limits and file formats](METHOD.md) · [Local AI Benchmark](https://github.com/vladprosper/local-ai-benchmark) · [MIT license](LICENSE)

Vladimir Stojanovski · [The Sovereign AI Enterprise](https://thesovereignai.substack.com/) · Independent project
