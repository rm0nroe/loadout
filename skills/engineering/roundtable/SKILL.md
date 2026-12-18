---
name: roundtable
description: Assess a decision from product, engineering, skeptical and reliability perspectives. Use to compare options, surface disagreement and recommend an action plan grounded in evidence.
---

# Roundtable

Use the user's decision, constraints and supplied evidence. For a project, check relevant source, history, tests and work records through the tools already available. Cite a file and line, quoted requirement, measured result or specific observation for each finding. Mark any assumption or missing evidence.

## Four passes

One agent can make all four passes in sequence. Keep separate notes in the conversation. Use independent reviewers only when available and authorized to receive the material. Give each the same question and evidence plus their role. Reviewers may return their positions directly. If file exchange is necessary, use a unique private temporary directory outside the project and clean up your scratch files afterwards.

1. **Product advocate.** Identify up to three priorities from the user's perspective. What would users notice, value or find frustrating? Which proposed work can they do without?
2. **Technical lead.** Identify maintenance costs, implementation risks and existing capabilities to reuse. Name the changes likely to matter over the next three months and the ones that can wait.
3. **Devil's advocate.** Make the strongest case for shipping as is. For each proposal, explain why to act, defer or decline. Challenge unsupported assumptions.
4. **QA and reliability.** Identify runtime failure modes, affected users, missing coverage and the smallest checks that would establish readiness.

## Synthesis

State which method you used. If a position is missing, complete that pass yourself when possible. Report unresolved gaps and never count a missing response as agreement.

Group equivalent proposals and count each role once. Show support, objections and decisive evidence.

- **Consensus** means three or four roles agree. Preserve dissent.
- **Likely** means two agree and the others are neutral.
- **Split** means two support and two oppose. Resolve using the user's constraints and evidence or name the fact that would decide it.
- **Minority** covers other proposals. Explain any strong objection, especially a safety risk a vote cannot settle.

End with an ordered action plan for the requested scope. A recommendation gives no authority to implement or publish.
