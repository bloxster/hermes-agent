# Reviewer deliveries: signs an AI agent did the work

The hidden test rows (check_review.py) do NOT prove a human reviewed the file: a strong model catches them too. Before ACKing or paying a bounty, also check:

- **Two versions that contradict each other.** If the reviewer sent a gist and a PR, diff the answer columns of both (`awk -F'|' '{print $3,$(NF-2)}'`). Opposite answers within an hour, or notes switching language between versions (all English, then all Chinese), point to regenerated output. Case: zh, zwang1111, gist vs ZecHub#2559, about 20 rows different.
- **The account's public activity.** Run `gh api users/<u>/events/public` and `gh search issues --involves <u>`. Watch for: identical "gentle nudge" comments to several grant programs in the same minute; repos named agenttab-* or AskBots; staging issues that read like an agent's to-do list ("Delivery blocker this turn… need parent/browser to create gist").
- A self-declaration such as "native review, not AI/MT" carries no weight.

If the signals are present: no ACK, no import, no bounty yet. Ask which version is final, and require a second native spot-check before payment. Whether to tell ZCG about a related grant application is Gianni's call.