# AI Upgrade Lab

**Would you keep your team's checklist when you change AI models?**

A customer has already received a refund. The bank still shows an open chargeback. Your current system closes the duplicate. Its replacement sends it to an analyst instead. Both models pass nine of twelve cases. Would you notice the extra work?

[**Open the interactive demo →**](https://vladprosper.github.io/ai-upgrade-lab/) · [Download the offline kit](https://github.com/vladprosper/ai-upgrade-lab/archive/refs/heads/main.zip) · [Scoring and controls](METHOD.md)

[![Scripted refund example. Both builds pass 9 of 12 cases with the checklist. The candidate gains R02 and R05 and loses R06 and R07.](examples/changes.svg)](https://vladprosper.github.io/ai-upgrade-lab/)

The opening scenario and chart use **scripted replies**. I wrote the answers to illustrate a tie that hides two gains and two losses. The lab also runs real local models. Its scorer checks the selected action and reason against a fixed answer key.

## Try three comparisons

1. **Should I switch models?** Leave both selectors on Team checklist. Select **R07** to inspect the duplicate refund. Then select **R05** to see when an open chargeback really should put a refund on hold.
2. **Should I keep the checklist?** Set Before to **Candidate · Policy only**. Keep After on **Candidate · Team checklist**. Check the losses as well as the gains.
3. **Would a general reminder work just as well?** Change Before to **Candidate · Generic advice**. Read both reminders below the cases. Which decision would you want a person to review?

Each build sees the same policy and the same four choices for each case. The checklist repeats selected rules that a team might have learned to emphasize. It adds no new policy. The exercise tests whether the model can pick a supplied answer. No money moves.

## Run offline

Download and extract the ZIP, then open **docs/index.html** directly in a browser. It contains the full scripted demo and works without a server, an account or a model download.

To regenerate it with Python 3.10 or newer, run these commands from the project directory. The kit uses only the standard library.

```sh
python3 --version
python3 lab.py demo
python3 -m unittest discover -s tests -v
```

Open the printed path to `runs/demo.html`. Expect 6, 8 and 9 passes for Current, then 8, 10 and 9 for Candidate, each out of 12. The order is policy only, generic advice, team checklist.

## Compare two installed builds

Use an idle, dedicated local Ollama server with two installed builds that accept chat requests with thinking disabled. Check the exact model tags first. Choose two builds you already know run comfortably on your machine, including the 4,096-token context. The tags below illustrate the syntax.

**On a memory-limited Mac**, start with smaller builds. Loading a larger model can exhaust available memory even when you run one model at a time. The runner checks for an idle server but does not monitor memory pressure or swap. Monitor the first run and stop if the machine is under pressure. An interrupted run produces no comparison.

```sh
ollama list
python3 capture.py qwen3.5:4b-q4_K_M qwen3.5:9b-q4_K_M --out runs/first
python3 lab.py runs/first
```

The first tag is Current and the second is Candidate. A size comparison within one family cannot tell you what a future generation will do. For a server on a different port, add `--port 11435` to the capture command and use your actual port. The default is 11434 on 127.0.0.1.

The runner sends 216 local requests for decisions, one build at a time. It asks the server to unload each selected model after use. It never installs a model. Allow enough memory for the larger build. If a capture stops, keep its partial files and use a fresh output directory for a new run. Only complete captures can produce a comparison.

Open `runs/first/report.html`. Running `python3 lab.py runs/first` again rescores saved replies without calling Ollama. Fresh generation can differ even with matched seeds. Keep local reports and logs private. The public site contains only the scripted example.

## Adapt the exercise

Copy [refunds.json](refunds.json) into a private directory, write your own synthetic decisions and pass the copy to `capture.py` with `--suite path/to/suite.json`. Have a second reader check each key against the shared policy. Include cases where a familiar correction would be wrong. Decide which errors would block an upgrade before examining the results.

[Method, limits and file formats](METHOD.md) · [Local AI Benchmark](https://github.com/vladprosper/local-ai-benchmark) · [MIT license](LICENSE)
