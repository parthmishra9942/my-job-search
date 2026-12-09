# The knowledge folder the agent works from

The agent never "remembers" facts about the candidate. It reads these files, and it is told to use **only** what is in them. Anything missing is asked, never invented.

| File | What it holds | Why it matters |
|:--|:--|:--|
| `profile.md` | Verified facts, preferences, cutoffs, avoid list | Single source of truth for CVs, forms and pitches |
| `screening_answers.md` | Answers the human already approved | Reused so the same question is never answered two ways |
| `forms_to_fill.md` | Which forms and portals exist and who fills what | Shows the human/agent split per form |
| `prompts.md` | Reusable prompts: fit score, scam check, apply run | Makes runs repeatable |

These are **placeholder copies** ("Alex Sample"). The real files stay private and are never committed.

Rule of use: the agent proposes, the human approves, the approved answer is saved here, and the next run reuses it.
