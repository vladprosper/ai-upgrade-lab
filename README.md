# AI Upgrade Lab

**Which decisions could go wrong when you switch AI models?** Compare two builds case by case and test whether your team’s checklist prevents new mistakes.

I gave IBM Granite 4.1 3B and Qwen3.5 4B the same 12 synthetic refund cases. With the same generic advice, **both scored 7/12**. Switching from Granite to Qwen would have fixed four cases and broken four others.

[**Explore the recorded comparison →**](https://vladprosper.github.io/ai-upgrade-lab/) · [Read the results](RESULTS.md) · [Download the offline kit](https://github.com/vladprosper/ai-upgrade-lab/archive/refs/heads/main.zip)

[![With generic advice, Granite alone passed R03, R07, R10 and R11. Qwen alone passed R02, R06, R08 and R12. Three cases passed on both and one on neither.](examples/recorded.svg)](https://vladprosper.github.io/ai-upgrade-lab/)

## Would you refund the keyboard?

The customer ordered a $44 keyboard 39 days ago. It arrived 30 days ago. The policy counts from delivery and includes day 30.

**Granite chose the correct $44 refund on all nine attempts** across three prompts. Qwen picked the correct option three times out of nine, once per prompt. In the [dashboard](https://vladprosper.github.io/ai-upgrade-lab/), start with **R03**. Then select **R08** to see the reverse. Qwen correctly put the refund on hold because the delivery date was missing.

| Recorded passes | Policy only | Generic advice | Team checklist |
| --- | ---: | ---: | ---: |
| IBM Granite 4.1 3B | 6/12 | 7/12 | **9/12** |
| Qwen3.5 4B | 7/12 | 7/12 | **10/12** |

Select **Granite before & after**, then **Qwen before & after**. The checklist added three passes for each model over the policy alone. Only one improvement overlapped. For your own rollout, decide which errors would block the switch before comparing totals.

Each case offers four actions with reasons. A pass requires at least two correct replies in three tries. The 216 recorded replies come from two specific builds on one Mac. The cases and reminders were written together. This exercise cannot show that corrections transfer to unfamiliar work or predict how a future model will behave.

**Would the checklist help on new work?** In a separate working paper on Zenodo, [*Do AI Corrections Transfer?*](https://doi.org/10.5281/zenodo.25528292), I tested eight reminders on 40 new problems. Compared with ordinary instructions, the reminders gave Qwen3.5 4B one more full pass and three fewer correct decisions. The 12 refunds here illustrate a different question. Which cases change when I switch models?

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

Open `runs/recorded.html`. Expect the six counts in the table above and zero invalid responses. Use `python3 lab.py demo` for the separate scripted example. [Reproduction details and troubleshooting](RESULTS.md#reproduce-the-comparison)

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

[Method, limits and file formats](METHOD.md) · [Local AI Benchmark](https://github.com/vladprosper/local-ai-benchmark) · [MIT license](LICENSE)

Vladimir Stojanovski · [The Sovereign AI Enterprise](https://thesovereignai.substack.com/) · Independent project
