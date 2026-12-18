---
name: break-it-down
description: Explain the last reply or supplied text in plain language using real names, numbered facts and no analogy. Use for requests such as "break it down", "unpack that" or "no metaphors".
---

# Direct Explanation, No Metaphors

Turn one confusing technical idea into a short direct explanation: **no metaphors, no analogies, no fictional settings**.

Use the conversation and the instructions here; no other skill or plugin is required. Preserve complete, readable sentences and the explanation structure below even when a terse writing style is active. Chat around the explanation can stay terse. These instructions shape the chat reply, not durable documents.

## Choose the source

Use explicitly supplied material first. Otherwise a bare request refers to the last assistant reply. If that reply was already an explanation, follow the pointer back to the original material. A number or short phrase selects a part of that material. If there is no source, say so in one line and stop.

Explain one idea at a time. For a numbered list without a pointer, explain the first item and offer the next. Mirror the user's invocation, including any prefix (for example, `$break-it-down 2` or `/break-it-down 2`). For plain requests, suggest "Explain item 2."

## Shape (when source context is available)

1. **First line = the point.** One blunt sentence in plain English. Name the real thing. Not “let me explain.” Example bar: `The HTTP status comes from the controller, not from the error’s name.`
2. **What’s going on, cap 5 numbered lines.** One fact or actor per line. Real names OK; each line = one job or one step. Short sentences.
3. **The mix-up or distinction.** If the source identifies an actual mistake, use “The mix-up:” and name both sides directly. Otherwise use “The distinction:” to explain the difference. Do not claim that the user or agent confused something unless the source says so.
4. **The rule.** One sentence they can reuse.
5. **Stop.** No recap, no “does that help,” no extra concepts.

## Hard rules

- Preserve the source's facts, counts, conditions, and uncertainty. Simplify wording without changing meaning. Keep each number or limit attached to the same quantity, condition, and starting point as in the source. Check the opening sentence and final rule for this too, not just the numbered facts. Distinguish retries from total attempts; do not invent timing, guarantees, or implementation details.

- A time limit bounds one specific span; restate that span, never a nearby one. "Stale for up to 30 seconds" bounds how long a cached entry can lag behind a change to the source after that change happens. It does not bound how old the entry is: an entry cached an hour ago is not stale if the source has not changed since. Write "after the source changes, the cache can keep serving the old value for up to 30 seconds," not "cached data is at most 30 seconds old." The same goes for timeouts versus durations and retry delays versus total wait.

- Assume they are smart and busy, not new to life. Do not baby-talk. Do not lecture CS.
- **No metaphors, analogies, or “imagine a…”**: not even a short one on line 1.
- Plain English over jargon, but keep real system names when they disambiguate (PaymentsController, AlreadyCaptured, BadPaymentRequest). Do not introduce new jargon to explain old jargon; explain necessary terms in plain words.
- Cap at five numbered facts. Split “do now” vs “later” if there are more.
- Do not dump full architecture, file paths, or HTTP tables unless they asked for the receipt too. Default = direct explanation only.
- Do not invent a second framing “for completeness.”

## Gold example (quality bar: match this density)

Apply the pattern to the current topic. The names and facts below are illustrative, not assumptions about the user's system.

They typed only `/break-it-down` after a paragraph about which HTTP status a payment retry returns.

```
The HTTP status comes from the controller, not from the error’s name.

1. A retry on an already-captured payment raises AlreadyCaptured inside PaymentMediator.
2. PaymentMediator refuses the retry before calling StripeGateway, so Stripe is never contacted.
3. PaymentsController is the only place that maps errors to HTTP statuses.
4. PaymentsController maps AlreadyCaptured to 500.
5. BadPaymentRequest is an internal error name. It does not set the status, even though it sounds like 400.

The mix-up: reading BadPaymentRequest and AlreadyCaptured as if they were HTTP statuses and reporting 400. The controller never returns 400 for an already-captured retry.

The rule: read the status mapping in PaymentsController before reporting a status; do not infer it from an error class name.
```

