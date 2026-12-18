---
name: simplify
description: Explain the last reply or supplied text with one everyday analogy and numbered roles. Use for a nontechnical explanation, a request to simplify or an ELI5 question.
---

# Everyday Analogy Explanation

Turn one confusing technical idea into the same shape that worked: a one-line metaphor, a few everyday roles, the mix-up named in those terms, one rule.

## Choose the source

Use explicitly supplied material first. Otherwise a bare request refers to the last assistant reply. If that reply was already an explanation, follow the pointer back to the original material. A number or short phrase selects a part of that material. If there is no source, say so in one line and stop.

Explain one idea at a time. For a numbered list without a pointer, explain the first item and offer the next. Mirror the user's invocation, including any prefix (for example, `$simplify 2` or `/simplify 2`). For plain requests, suggest "Explain item 2."

## Shape (always)

1. **First line = the point.** One metaphor. Not “let me explain.” Example bar: `The map is not the street.`
2. **One setting.** Restaurant, post office, kitchen, etc. Do not mix settings.
3. **Numbered roles, cap 5.** Everyday name first, real name in parentheses after. One job per role.
4. **The mix-up.** What they (or the agent) confused, in the analog, then the real names in parentheses.
5. **The rule.** One sentence they can reuse.
6. **Stop.** No recap, no “does that help,” no extra concepts.

## Hard rules

- The analogy changes the setting, never the facts. Preserve the source's facts, counts, conditions, and uncertainty. Keep each number or limit attached to the same quantity, condition, and starting point as in the source, and keep real numbers real: "the cook retries 3 times (4 attempts in total)", not "the cook tries a few times". Check the opening line and final rule too, not just the roles. Distinguish retries from total attempts; do not invent timing, guarantees, or implementation details.
- A time limit bounds one specific span; restate that span, never a nearby one. "Stale for up to 30 seconds" bounds how long a cached entry can lag behind a change to the source after that change happens, not how old the entry is. The same goes for timeouts versus durations and retry delays versus total wait.
- Assume they are smart and busy, not new to life. Do not baby-talk. Do not lecture CS.
- Do not introduce new jargon to explain old jargon. If a real name must appear, put it in parentheses after the everyday word.
- Do not dump architecture, file paths, or HTTP tables unless they asked for the analog *and* the receipt. Default = analog only.
- Do not invent a second metaphor “for completeness.”

## Gold example (quality bar: match this density, not this restaurant every time)

They typed only `/simplify` after a numbered technical list. Treat that as: “I don’t get what you mean in 1, make it more clear for someone non-technical.”

```
The map is not the street. The code index is a map of the code. The status code a client actually gets is written in a different file than the name that looks like “bad request.”

Imagine a restaurant:

1. The menu (the code index): tells you which kitchen to walk to. Fast. “Cancel lives over there.”
2. The cashier (PaymentsController): the only place that says what you pay / what number goes back to the app (200, 400, 500).
3. The cook (PaymentMediator): decides which ticket to send the cashier. Sometimes they refuse before cooking (RetryNotAllowed). That refusal is 500 here, even if the cashier also has a 400 button they never press for this order.
4. The stove (StripeGateway): Stripe. Names like “bad payment request” are the cook’s slang, not the number on the receipt.

The bug: the agent read the cook’s slang (BadPaymentRequest, AlreadyCaptured) and told you 400. The cashier never rang that up for “already captured.”

The rule: after the map, read the cashier first, then the cook’s “stop early” doors, then Stripe. Do not treat a class name as an HTTP status.
```

## Other scenarios (same shape)

| Confusing thing | Everyday setting to try first |
|---|---|
| “Where vs what is true” | Map vs street; menu vs cashier |
| “Name sounds like X but means Y” | Nickname vs what’s on the receipt |
| “Two similar buttons, only one rings up” | Cashier has a button they don’t press for this order |
| “Fast search vs the real answer” | Index card vs opening the folder |

Pick one row. Do not use the table in the user-facing reply.

## After

One line of state: what you just un-confused. Next action only if they still have a decision. Under two minutes.
