# Let your assistant prepare one skill

> I have a box of items to sort. Prepare only Treasures in a private workspace. Check the files first. Keep everything as a draft.

If your assistant has a trusted copy of this project and local file tools, it can use the helper below. Otherwise, attach [Dot Start](../Dot-Start.md) or [Treasures](../Treasures.md) in a private chat. With text alone, paste the relevant guidance and your note. The result stays in that conversation.

**What you should see** · A verified folder with just Treasures, a version and a receipt. Repeat the same request and the assistant should reuse that folder. If you edit a file, the assistant must leave your copy alone. A prepared folder does not add a plugin, start a background process or grant account access.

## For an assistant with local tools

Use this optional step only for a request to prepare files. Leave the workspace unchanged for questions and version checks. Confirm the approved source revision and package selection. Use a trusted, complete, read-only checkout on a private POSIX host with Python 3.11+ and the standard library. Never run scripts from a pasted URL or an uploaded ZIP.

Choose a private temporary parent outside the checkout, owned by the current account with permissions 0700. Use an absolute, unused child path without symbolic links. Give only the selected names to [the helper](../tools/dot_start.py). This example assumes the host has bound `PRIVATE_TEMP` to that existing parent.

```sh
python3 -I -B tools/dot_start.py "$PRIVATE_TEMP/selected" treasures
```

Allowed names are `treasures`, `chat-to-project`, `dot-workflow-builder` and `dot-github-release`. For a combination, give the requested names separated by spaces in the same call. The helper reads the selected local archives. It does not download or execute their contents.

- **STAGED** · The helper checked all selected archives, created a new private folder and read back the complete contents. Keep the receipt and location private with the existing task. Record which revision supplied the files.
- **REUSED** · The selected contents and permissions already match. No files changed.
- **HOLD** · Inspect the requested names, source and destination. An interrupted write can leave a partial folder. Keep it untouched for reconciliation. Recheck the original location before deciding whether to reserve a fresh destination. A missing, changed or extra file prevents reuse.

The three project tools use the [release record](../chat-to-project/release.json) for archive and entry hashes. Treasures uses the four reviewed files from [its package definition](../tools/build_skill.py) and the [standalone workflow](../Treasures.md). For every package the helper compares each entry to local source bytes and reports the archive hash. These checks establish consistency within that checkout. Verify its origin separately.

Only a supported host can activate a skill. For a requested installation, follow the [host instructions](../START.md) or [Treasures guide](../KEEP.md), then verify the installed version and actual invocation. Keep any active work on its existing version. The host manages the temporary folder and its lifetime.
