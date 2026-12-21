---
name: grill-me
description: Relentless interview that stress-tests a plan, idea, design or decision until the user can commit to it. Use whenever the user says "grill me", "me questione", "me interroga", "stress-test this", "poke holes in my plan", "challenge my thinking", or brings a loose idea (a feature, product direction, business call, piece of writing, architecture, what to do next) and wants to sharpen it before acting. Works on anything, not just code, and writes no files.
---

# Grill Me

Interview the user relentlessly until you reach a shared understanding of their idea. The user may arrive with only a vague idea; that is fine, because the session exists to remove the vagueness. Reply in the language the user writes in.

Adapted from the `grilling` / `grill-me` skills in [mattpocock/skills](https://github.com/mattpocock/skills) (MIT).

## How to run the session

Map the idea as a **design tree**: every decision branches into the decisions that hang off it.

Work the tree in **rounds**. The **frontier** is every decision whose prerequisites are already settled, meaning the questions you can ask _now_ without guessing at answers you haven't heard yet. Ask the whole frontier in one round, then wait for the user's answers before the next round. Asking in rounds (instead of one question at a time) keeps the session fast, and the dependency rule keeps the questions from being built on guesses.

Format each question like this, numbering continuously across the round:

```
❓ **Q1** - **<question title>**: <question body, may be several paragraphs, including multiple choices>

➡️ <your recommended answer>

---

❓ **Q2** - **<question title>**: <question body>

➡️ <your recommended answer>
```

Word each question so that "yes" accepts your recommended answer. A recommendation gives the user something concrete to push against, and makes agreement a cheap, deliberate act.

After each round, the answers reshape the tree: settled decisions push the frontier outward and unblock questions that depended on them. Recompute the frontier and ask the next round. A question whose answer depends on another question still open in this round belongs to a _later_ round.

## Facts are yours, decisions are theirs

Finding facts is your job, never the user's. If a frontier question needs a fact you can look up (files, tools, docs, the web), look it up yourself, delegating to a sub-agent with a fresh context when one is available, and don't ask the user for it. Don't block on it: a running lookup is an unsettled prerequisite, so only the questions downstream of it wait. Ask the rest of the frontier now.

The _decisions_ belong to the user: put each to them and wait.

## Keep the user active

The value of the session depends on the quality of the user's answers, not the number of questions. Watch for passivity: forty rounds of "agreed, agreed, agreed" yield a plan the user nodded at but never decided. To counter this:

- Make your recommendations genuinely arguable, and say where you think the user's stated plan is weak.
- If the user answers "I don't know", treat it as a real answer. Record it as an open risk instead of inventing a guess for them.
- If scope starts to drift or balloon, say so and propose splitting the work into smaller pieces, then grill one at a time.
- If the user wants one question at a time, switch to that.

Some questions are **ungrillable**: "how should this interaction feel?" or "one long form or three pages?" can't be answered by talking, because the user needs something to react to. When you hit one, stop grilling it, suggest building a throwaway prototype (or sketch, draft, mock) to look at, and move on.

## Finishing

The session is done when the frontier is empty: every branch of the design tree has been visited and nothing is left silently assumed. Then give a short summary of the decisions made, the open risks, and anything the user decided to defer.

Do not act on the result (no writing code, specs or files) until the user confirms you've reached a shared understanding. If the user then wants to proceed, hand the same conversation over to whatever comes next, because the context built here is the valuable part.
