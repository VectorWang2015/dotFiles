# ARIS for DSH 0.3.0-rc.4 — private candidate

`0.1.1-local.6` ports the local Research integration on the published `dsh-aris@0.1.1` runtime. It retains 83 audited top-level skills from [2132036](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/tree/2132036060e03e8d0df69a4b21e5971819c0c2d6); latest upstream main **is not included**. [Decisions and integration limits](LOCAL-CHANGES.md) · [中文](README_CN.md).

The default package entry publishes `ARIS_REPO` when unset, projects Codex continuation metadata, and supplies a local-browser-only read-only dashboard. It does not expose a global skill catalog. The explicit `research` preset mounts the isolated `dsh-aris/skills` provider with the local grants (Document replaces Office; no tool-cordis, apply_patch or plugin management) and previous Ralph/compaction policy. Neither the default preset nor the selected model is overridden.

Requires the exact RC.4 peers in the manifest, Node `^24.22.3 || >=26.13.1` and Python 3.9+ for the Codex stdio bridge. Authentication and actual model review are not part of offline testing. Do not substitute `npm install dsh-aris@latest`: it lacks these local changes. Do not activate alongside an existing runtime or old global skills mount; this candidate is not a deployment approval.
