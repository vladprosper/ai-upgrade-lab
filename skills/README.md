# Companion agent skill

[ai-model-upgrade-review](./ai-model-upgrade-review/SKILL.md) is a free, model-agnostic workflow for checking what changes when replacing a model, planning a shadow comparison and rehearsing business recovery. It does not deploy, use the original experiment as production authorization, or call a model by default.

Install with a compatible agent skill manager, for example:

```sh
npx skills add vladprosper/ai-upgrade-lab --skill ai-model-upgrade-review
```

Alternatively, copy the skill directory into your agent's skills folder. See the skill for a worked example, evidence limitations and original reproduction instructions.

The new skill is MIT-licensed under its own [LICENSE](./ai-model-upgrade-review/LICENSE). The original recorded experiment and Zenodo software archive are unchanged.
