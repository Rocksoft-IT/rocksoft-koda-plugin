---
change_id: rs-feature-attachments
title: Clients can attach text files to a feature request
status: archived
created: 2026-12-06
updated: 2026-12-08
archived_at: 2026-12-08T09:28:08Z
---

## Notes

https://github.com/Rocksoft-IT/rocksoft-koda-plugin/issues/26

<!-- rs-feature · track: feature · client: piotr@rocksoft.pl · repository: Rocksoft Koda Plugin · feature: 7c3e9a14-5b2d-4f81-9e6a-2d4b8c1f0a37 -->

## Summary

Clients sometimes want to add original documentation, research or other text material that is needed to build their request. `rs-feature` should let them attach several text files in chat, show them in the draft, and send them with the issue. Rocksoft Flow holds the files before the issue exists and posts them on the issue (Rocksoft-IT/n8n-hosting#190); rs-skills later commits them to `context/attachments/<issue-number>/` in the repository (Rocksoft-IT/rs-skills#92).

## Problem & context

- **Who:** clients using rs-feature in Claude Desktop/claude.ai, Claude Code and Codex.
- **Today:** the only way to pass material is to paste it into the conversation, where it gets summarized into the body or lost.
- **Constraint:** the skill runs in hosts with no local files and no shell; files come in as text in the chat.

## Scope

### In scope

1. New optional step after the repository context (Step 2): ask once whether the client has files to attach (documentation, research, other material). Skip silently when the answer is no. The client can also offer files at any later point before sending.
2. The client pastes each file's text (or the host provides an attached text file's content); `rs-feature` asks for a file name when missing and a one-line description, then shows the list (name, description, size) and the client confirms it.
3. The draft issue gets an `## Attachments` section listing each file and its future path `context/attachments/<issue-number>/<name>`. The file content is not copied into the body.
4. After the client's explicit yes on the draft, `rs-feature` calls `upload_attachment` once per file, then `create_feature_issue` with `attachments: [attachment_id…]`.
5. Multi-repository batch: the client says which repository each file belongs to; uploads are done per repository right before that repository's `create_feature_issue`.
6. Update `SKILL.md` (tools list, new step, Step 5/6, Guardrails), `references/issue-template.md` (`## Attachments`), `docs/flow-contract.md` (new tools, field and limits), README/USAGE and `tests/`.

### Limits checked before sending (same as Rocksoft-IT/n8n-hosting#190)

- At most 5 files per issue, at most 60 KB per file, UTF-8 text only, extensions `md, txt, csv, json, yaml, yml, xml, html`, name `^[A-Za-z0-9][A-Za-z0-9._-]{0,99}$`, unique names.

### Out of scope (non-goals)

- Binary files (PDF, docx, images).
- Reading files from the client's disk; Guardrail 1 (no local files, no PRs, no `create_spec_pr`/`create_change_pr`) stays.
- Attaching files to an issue after it was created (that is `attach_files_to_issue` / the rs-skills script, not rs-feature).

## Related repositories

- **N8N Hosting** (`Rocksoft-IT/n8n-hosting#190`): new `upload_attachment`, `attach_files_to_issue`, and `attachments` on `create_feature_issue`; posts attachment comments.
- **RS Skills** (`Rocksoft-IT/rs-skills#92`): reads attachment comments and commits files to `context/attachments/<issue-number>/` on the change branch.

## Acceptance criteria

### AC-01: No files, no change

- **Given** the client has no files
- **Then** the conversation and tool calls are identical to today (no `upload_attachment`, no `attachments` field)

### AC-02: Two files sent with the issue

- **Given** the client confirmed two text files and the draft
- **When** they say yes
- **Then** `upload_attachment` is called for each file with the text unchanged, and `create_feature_issue` receives both returned ids; the success message lists the attached files

### AC-03: File outside the limits

- **Given** a file over 60 KB, a non-text or disallowed format, more than 5 files, or a duplicate name
- **Then** `rs-feature` tells the client before sending anything and asks how to proceed (shorten, rename, drop)

### AC-04: Upload fails

- **Given** `upload_attachment` returns an error
- **Then** no issue is created, the error is shown verbatim, one retry is offered, and on a second failure the draft and file contents are printed for the Rocksoft contact

### AC-05: Server without the new tools

- **Given** `upload_attachment` is not exposed in the session
- **Then** the client is told the files cannot be attached automatically and is offered to send the issue without them, with the files printed for the Rocksoft contact

### AC-06: Explicit confirmation

- **Given** any request with attachments
- **Then** nothing is uploaded before the client's explicit yes on the full draft including the attachment list

## Constraints & preserved behavior

- Depends on Rocksoft-IT/n8n-hosting#190 being deployed (tools and field exposed through the MCP gateway).
- Existing behavior for requests without files, tenant-access handling and multi-repository batches stays unchanged.

## Metadata

- **Client:** piotr@rocksoft.pl
- **Repository:** Rocksoft Koda Plugin (git@github.com:Rocksoft-IT/rocksoft-koda-plugin.git)
- **Feature:** 7c3e9a14-5b2d-4f81-9e6a-2d4b8c1f0a37
- **Track:** feature
- **Created with:** rocksoft-koda rs-feature 0.8.1

---
<!-- rs-feature:meta -->
- client: piotr@rocksoft.pl
- requested-by: piotr@rocksoft.pl
- track: feature
- plugin: rocksoft-koda/rs-feature 0.8.1
- created: 2026-12-06T22:29:50.209Z
- feature: 7c3e9a14-5b2d-4f81-9e6a-2d4b8c1f0a37

