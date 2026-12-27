# AI Model Upgrade Review

Use when you already have a model or prompt and want to understand what would change if you replace it. This free skill turns the research into instructions a compatible AI agent can use. It is available independently of the original experiment and needs no model API, paid integration or live access for planning or reviewing supplied replies.

## Install

With an existing compatible agent and the Skills CLI (Node.js and network access are needed for the install):

```sh
npx skills add vladprosper/ai-upgrade-lab --skill ai-model-upgrade-review
```

Or copy the [skill directory](./ai-model-upgrade-review/) into the agent's skill folder. Read its [SKILL.md](./ai-model-upgrade-review/SKILL.md) before use. The skill does not run the original lab automatically.

## Try it with a short prompt

> We use a model to recommend refunds. Compare these two models' recorded replies against the same policy, show which cases improve and regress, and flag any newly wrong decisions that would block the switch.

Expected output: A case-by-case comparison, evidence of the business effects, potential blockers, and a proposal for a shadow comparison and rollback rehearsal.

## Where this fits

- [Business AI Acceptance Benchmark](https://github.com/vladprosper/local-ai-benchmark/tree/main/skills/business-ai-acceptance-benchmark): select a model for an actual job.
- [AI Model Upgrade Review](https://github.com/vladprosper/ai-upgrade-lab/tree/main/skills/ai-model-upgrade-review): compare a current model and a proposed replacement.
- [AI Agent Recovery Review](https://github.com/vladprosper/agent-recovery-lab/tree/main/skills/ai-agent-recovery-review): plan recovery after an interruption or revoked authorization.

The experiments are separately documented at the root of each repository. Their findings come from specific synthetic workloads and are not production acceptance criteria. The skill and its examples are independent guidance; using them does not establish that a model or workflow is safe.

The new skill is MIT-licensed under its own [LICENSE](./ai-model-upgrade-review/LICENSE). The original experiment and Zenodo archive remain unchanged.
