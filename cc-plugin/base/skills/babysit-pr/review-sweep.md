# Review sweep

One sweep handles every review thread and every finding on the head commit of a PR. `babysit-pr` runs one sweep in each round that has findings. `--once` runs one sweep and no loop.

Review threads and their resolved state are only in the GitHub GraphQL API. The REST API cannot read `isResolved` and cannot resolve a thread. `gh pr view --comments` does not show inline review threads. Use `gh-pr-comments.ts` for all thread work.

## Commands

```bash
COMMENTS="${CLAUDE_PLUGIN_ROOT}/skills/babysit-pr/scripts/gh-pr-comments.ts"

bun $COMMENTS list                                # unresolved threads and findings on head
bun $COMMENTS list --all                          # also resolved threads and older findings
bun $COMMENTS json                                # threads as JSON
bun $COMMENTS findings                            # review bodies and PR comments on head, as JSON
bun $COMMENTS handle  --thread <id> --body "..."  # reply and resolve
bun $COMMENTS reply   --thread <id> --body "..."  # reply only
bun $COMMENTS resolve --thread <id>               # resolve only
bun $COMMENTS verify                              # exit 1 if a thread is unresolved
```

The script gets the repo and the PR from the current checkout. `--repo owner/name` and `--pr N` override them. Thread ids are GraphQL node ids. Pass them back with no change.

For a reply with more than one line, use a heredoc, so that backticks and quotes stay correct:

```bash
bun $COMMENTS handle --thread PRRT_xxx --body "$(cat <<'EOF'
Fixed in <sha>: ...
EOF
)"
```

## Steps

1. **Read.** Run `list`.
2. **Verify each claim** before you change code. Bot reviewers are often correct, and sometimes wrong with confidence. Read the code that the comment points to.
3. **Fix** each real problem. Put the fixes in a commit that is separate from the original work, so that the reviewer can see the change.
4. **Push** the fixes. A thread that you resolve before the fix is on GitHub looks dismissed.
5. **Reply** to each thread. Also reply to the threads that you decline.
6. **Resolve** each thread.
7. **Check** with `verify`.

## Verify a claim

Do not fix only because a reviewer says so. Find the evidence for each comment:

- **"This breaks convention X."** Read the convention (`CLAUDE.md`, `AGENTS.md`, or the linked lines). Then check whether the code near it follows the convention. A rule that the file already breaks is a different problem from a rule that this PR breaks.
- **"This reference is stale" or "this will break."** Search for the reference. Make sure that the target is gone. Search for other instances that the reviewer did not see.
- **"This is a bug."** Write the input that fails. If you cannot, say so in the reply. Do not make a speculative change.

If a fix must not change behavior (for example, a refactor that the reviewer asked for), prove it. Compare the output before and after, or run the test that covers it. Write the proof in the reply.

### If the fix is a new enforcement rule

A finding about one instance often means that the whole class needs a lint or CI check. The check is also code, and it can be wrong. A wrong check is worse than no check, because it makes the next person delete working code to get a green CI.

- Before you enforce a rule, search for each consumer of the file or convention that the rule makes invalid. A file that looks unused in one delivery path can be necessary in a different path.
- Prove that the check fails. Add each failure that the check must find, and make sure that the check exits non-zero.
- Make sure that the check runs. A check in a job that runs only on a change flag must have a flag that matches the files that the check guards. Follow the flag to the path.

## Write the reply

Give the result, the commit sha, and the reason. The next reader must not need to find the reason again.

- **Fixed:** give the sha, the change, and how you verified it.
- **Fixed in a different way:** give what you did and why. Reviewers often find a real problem and suggest a worse fix.
- **Declined:** give the technical reason. Offer a follow-up if one is necessary. Do not resolve a thread with no reason. A decline with a reason resolves the thread. A decline with no reason dismisses it.
- **Partly fixed:** say which part you did not fix, and why.

Do not thank the reviewer. Use one line of acknowledgement or less, then the content.

**Findings outside threads** (review bodies, bot summary comments) have no thread to resolve. Answer them in one PR comment (`gh pr comment`). Name each finding and its result. Use the same rules as for a reply.

## Traps

- **Resolve before push.** The thread is resolved, but the code on GitHub does not have the fix. Push first, then reply and resolve.
- **`gh pr view --comments` looks empty.** It does not show inline review threads. Use `list`.
- **A bot reviews again after a push.** It can open new threads or findings. Run `list` again after the push, and do one more sweep.
- **Outdated threads** (`outdated` flag) point to lines that moved. Reply to them. The point of the comment usually stays true.
- **Resolve all threads to get a green PR.** A resolved thread says that you addressed the concern. If you did not address it, say so in the reply.

## Definition of done

- `bun $COMMENTS verify` exits 0.
- Each thread has a reply with content.
- Each finding outside threads has an answer in a PR comment.
- The fixes are committed, and the branch is pushed.
