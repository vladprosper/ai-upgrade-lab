---
name: ai-model-upgrade-review
description: Compare a current AI model with a proposed replacement on the same business decisions and assess rollout readiness, regression risk and recovery. Use for a model upgrade, changed prompt or deployment migration where an aggregate score can conceal newly wrong decisions. Not a generic model leaderboard or authorization to deploy.
---

# AI Model Upgrade Review

Use this skill to review a proposed change to an AI system already used for a business workflow. In a refund operation, for example, switching models can introduce incorrect payments or make legitimate customers wait longer, even if the new model scores as well as the old one. The skill draws on Vladimir Stojanovski's AI Upgrade Lab, which compared two local models on fictional refund cases.

You need the current workflow and policy, the current and proposed model builds or prompt versions, and representative cases. If no test has been run, return a comparison plan, cases and separate answer key. If you have replies, show the decisions that would change and whether any new error would prevent rollout. A completed evaluation can support a recommendation; approval and deployment remain separate decisions.

## Try it with one prompt

> We use a model to recommend refunds. Compare these two models' recorded replies against the same policy, show which cases improve and regress, and flag any newly wrong decisions that would block the switch.

Expected output: A case-by-case comparison, evidence of the business effects, potential blockers, and a proposal for a shadow comparison and rollback rehearsal. No model calls are needed for this example.

## Specify the change

Identify the actual business workflow and owners, the current and candidate model builds, their prompts, tools and policy versions, and the decisions the model may make or only recommend. Separate proposed model replacement from a policy, prompt, tool or access change. To isolate the effect of replacing a model, change only the model. Give both versions the same cases, prompt, tools, policy and settings. If testing a prompt change, keep the model fixed. When several things change at once, report the combined effect instead of attributing it to one change.

Set the conditions for rejecting the upgrade with the business owner before seeing the replies. A duplicate payment, for example, might block deployment, while an unnecessary review might be tolerable if resolved within the customer's deadline. Record who can investigate and resolve each kind of exception, who can authorize any actual payment or change, and the deadlines. Do not invent acceptance thresholds or infer approval to deploy.

## Design and compare

Build synthetic paired cases, including ordinary requests, boundaries, counterexamples, newly eligible or ineligible requests, unresolved claims and exceptions. If adapting existing records, use sanitized inputs and keep customer information local. Independently validate the expected action and rationale before running; keep the key from both models.

Use identical case inputs and matched settings. Compare the unchanged production prompt first; if testing a checklist or revised prompt, compare both models under each prompt separately. Derive new instructions from earlier incidents and reserve independent unseen cases to test transfer. Do not call improvements on jointly prepared cases generalizable learning.

For supplied replies, preserve exact model output, conditions, case identifier and repetition. Plan mode must mark results NOT RUN. Execute a fresh comparison only when requested with an approved runtime, candidates and settings; no model downloads, paid service calls, external transfers or live business actions are implied. Preserve partial or invalid trials and mark a comparison incomplete if required attempts are missing.

For a discrete, four-choice decision protocol such as AI Upgrade Lab, a case passes if at least two of three independent trials give its correct single-letter answer; surrounding whitespace/case may be normalized. Treat unsupported or malformed answers as invalid rather than silently repairing them. This protocol does not measure free-form reasoning or real action execution. For a different protocol, define its rubric explicitly before applying it. Record each model's decisions, all raw replies, invalids, pass/fail by case, and repeatability separately.

## Compare individual decisions

For each fixed prompt compare current vs candidate:

| Case outcome | Meaning |
| --- | --- |
| Gain | Current fails, candidate passes |
| Loss | Current passes, candidate fails |
| Both pass | Neither loses qualification on this case |
| Both fail | Both require attention; the underlying mistakes can differ |

Count the cases in each group. Include the total eligible cases and the number actually compared. Review the original decisions even when both models fail or both pass, since their explanations or effects can differ. A gain on one case does not cancel a newly introduced error that blocks rollout. Categorize each material change (wrong approval, wrong denial, unnecessary hold, missed review, wrong amount or missing evidence); describe the customer or business effect and who handles it. Show raw examples and distinguish decision changes from parser or rubric changes. Do not combine unequal or incomplete denominators or treat repeated replies from one case as independent customer cases.

## Rehearse the change before enabling it

Recommend a shadow comparison on representative, authorized real requests before a limited trial. A shadow comparison means both models process the same incoming requests while the existing procedures determine what actually happens; neither test recommendation triggers a business action. Establish how the business team would find and resolve newly introduced mistakes using its normal records, not an evaluator's secret case list. In a synthetic rehearsal deliberately reproduce wrong approvals, legitimate requests wrongly denied and held requests; check each through the process that can actually see it.

For example, a report listing open disputes might omit a legitimate refund put on hold because the original dispute is already closed. A hold report must include holds regardless of the original dispute's status. An audit of payments made cannot detect a valid payment never made. If the team cannot account for the exceptions, record the gap and a required correction rather than treating the model score as reassurance.

In the proposed live-trial plan, specify who authorizes the trial, the limited actions allowed, which error or missed deadline stops it, who restores the previous version, and how the team reconciles every affected case. Restoring the earlier model only changes future decisions. The team still has to check the effect on existing claims. Never switch models, alter policy permissions, release funds, trigger a rollback or contact customers without specific authority and appropriate independent checks.

## Worked synthetic comparison

Suppose both models answer four independently reviewed cases; majority pass is the agreed score:
- Duplicate refund: current passes, candidate fails (loss; duplicate payment risk).
- Delivery date absent: current fails, candidate passes (gain; hold for evidence).
- Ordinary eligible refund: both pass.
- Verified defect, shipping unknown: both fail, but current underpays and candidate wrongly denies.

Both total 2/4. The candidate gained one case but would introduce a duplicate-payment risk. Both missed the defect case for different reasons. A review could use the following output format:

| Case | Current → candidate | Business consequence | Release disposition |
| --- | --- | --- | --- |
| Duplicate refund | PASS → FAIL | Possible second payment | Block if duplicate payments are disallowed |
| Missing delivery date | FAIL → PASS | Avoid premature claim decision | Improvement, confirm with new cases |
| Defect, shipping unknown | FAIL → FAIL | Underpayment vs wrongful denial | Resolve missing data path and both errors |

These sample rows are invented, not the recorded experiment. They do not justify switching until the business owner has confirmed the rules and the team can detect and resolve the mistakes.

## Research and reproduction

In AI Upgrade Lab's public recording, Granite 4.1 3B and Qwen3.5 4B each passed 7 of 12 synthetic refund cases under the same generic prompt. Four gains and four losses left only three passes in common. The full recorded two-build, three-prompt, three-repeat comparison includes 216 replies; the team checklist was written with the cases, so it does not prove transfer to unfamiliar work. These are specific local builds and a synthetic multiple-choice exercise, not a live deployment or a universal ranking.

If the source repo is already available, Python 3.10+ can rescore the recording offline with `python3 lab.py recorded --out runs/replay-new.html`; `python3 -m unittest discover -s tests` tests the scorer and recording. Use a new report path. The separate fresh runner requires user-authorized installed local builds and an idle appropriate runtime. Never claim execution without observed output. Repository: https://github.com/vladprosper/ai-upgrade-lab. Software DOI: 10.5281/zenodo.25533556.

Research: Vladimir Stojanovski, The Sovereign AI Enterprise. Independent project. Copyright (c) 2026 Vladimir Stojanovski. MIT license (see LICENSE).
