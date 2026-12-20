---
name: frontend-art-direction
description: Design or polish one web screen against its brief and design system. Use for visual hierarchy, typography, layout, and interaction states; deliver a focused UI change with browser evidence when available.
license: Apache-2.0
---

# Frontend art direction

1. **Identify the job.** Name the audience, primary action, screen and important content. Inspect the current UI and existing tokens and components. If this is a polish pass, capture a baseline at a desktop and a narrow mobile width before editing, if a browser is available.
2. **Choose a visual direction before coding.** State why the direction serves this brief. Sketch the content order and pick a compact set of type roles, spacing and color tokens, and one distinctive element. For an existing product, use its design system unless asked to change it. Reject a choice that would look equally plausible on an unrelated page.
3. **Build the smallest coherent change.** Make the important content easy to scan and the primary action unambiguous. Keep secondary elements quieter. Remove decoration that competes with the content; avoid generic hero layouts or effects that don't serve this screen. Use specific labels and actionable empty and error states. Preserve behavior outside the requested scope.
4. **Check the rendered result.** At the same widths, verify hierarchy, wrapping, overflow, and the primary interaction. Check keyboard operation, visible focus, contrast, and reduced-motion behavior where applicable. Inspect loading, empty, and error states that the change affects. Fix the most consequential issue found; don't redesign unrelated screens.
5. **Report the result.** Give the visual intent, one or two concrete changes, and the screenshot paths or what blocked visual verification. For a new screen, show the result without manufacturing a “before.”

## Attribution and modification notice

Modified from Anthropic's [frontend-design](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/frontend-design/SKILL.md) in [anthropics/skills](https://github.com/anthropics/skills), commit `c82f95bc9d46711013adb11f692bcd915f559ce0`, under [Apache License 2.0](LICENSE.txt). Renamed and rewrote the skill as a concise, agent-neutral single-screen workflow; added existing-design-system constraints and a before/after browser checklist, and omitted upstream style catalogs and examples.
