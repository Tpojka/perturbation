# Changelog

All notable changes to this project are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

Perturbation is on the Chrome Web Store: <https://chromewebstore.google.com/detail/perturbation/paljjiahmjdecmamlpbhnhgmmegoildo>.

### Changed

- **The installer's closing steps lead with the Chrome Web Store.** It lists the browsers you ticked, gives the store link, and keeps "Load unpacked" with the folder as the alternative, adding that using both shows two lamps. Edge and Opera, which ask before they take an extension from another store, get a note saying so.
- **The README and the website lead with the store too:** a link at the top of the README and a button on the site, store-first steps for each browser, "Load unpacked" as the alternative, and a note to remove a hand-loaded copy. Mute switches and row order carry over, because the native host keeps them.

### Fixed

- **A Claude Code notification names the project its session was started in.** It named the folder Claude happened to be in at that moment, so a session that had looked into another project was announced under that project's name.

## [1.3.2] - 2026-12-07

The native host accepts the Chrome Web Store's copy of the extension. Run the installer again to get it.

### Changed

- **The native host allows two extensions:** the unpacked copy, `jbibmafopagpblieglanmabkegglkpgo`, as before, and the Chrome Web Store's copy, `paljjiahmjdecmamlpbhnhgmmegoildo`. The store gave its copy an ID of its own at the first upload and ignored the key that was meant to keep the old one. Until the installer runs again, a host from an earlier version refuses the store copy, and its lamp stays grey.
- **`doctor` checks each ID separately**, and names the missing one when an older install allows only the unpacked copy.

### Removed

- **`webstore/pack.py --key-pem`.** The store item exists and its ID is fixed, so the option could only put the private key into a ZIP for nothing.

## [1.3.1] - 2026-12-07

Ready for the Chrome Web Store. Nothing changes for an existing install.

### Added

- **`webstore/`, everything a Chrome Web Store submission needs.** `webstore/pack.py` builds the ZIP to upload, `dist/perturbation-<version>-webstore.zip`. It holds `extension/` byte for byte, except that the manifest loses its `key`, which the store refuses on a first upload, and the build stops if the manifest breaks one of the store's limits. `--key-pem` adds the private key as `key.pem` for a first upload that tries to keep the extension ID. It first checks that the key is the private half of the manifest `key`. Next to the script are the screenshot and the small promo tile the store requires. `webstore/README.md` holds the listing text, the privacy answers, and how to check the store's item ID against the one the native host allows.

### Changed

- **The extension's description is shorter:** 118 characters instead of 134, without "on this machine". The store allows 132, and shows the description as the listing summary.

## [1.3.0] - 2026-09-25

Any Chromium browser, not only Chrome. The installer asks which ones, registers each separately, and takes the registration away from the ones you untick.

### Added

- **A browser picker in the installer.** Chrome, Edge, Brave, Opera, Vivaldi, Arc and Chromium are listed like the agents are, with the ones found on the machine pre-checked, and Space or the number keys to toggle. Non-interactively: `--browsers chrome,brave`, or `--browsers all`.
- **`set browsers chrome,brave`**, the counterpart of `set agents`, to change the set later without touching anything else.
- **One module per browser**, in `perturbation/browsers/`, following a contract of their own the way agents do. A new browser is one module and one line in `MODULES`; see `docs/adding-a-browser.md`.
- **`status` and `doctor` report per browser:** which ones are registered, where, and — on macOS and Linux — which ones have actually started a host, by looking for host processes and naming their parent browser. A registration is a file; a running host is proof.
- **The doctor names left-over registrations** from a browser you have since unticked.

### Changed

- **The native host is registered once per chosen browser** instead of only with Chrome. Some browsers read Chrome's folder as well — on macOS, Brave and Opera both do — but that behaviour is undocumented, differs per platform, and leans on a browser you may not have. Chrome is no longer required at all.
- **Uninstall sweeps every browser it knows,** on every OS. It used to remove only Chrome's registry key on Windows.
- An install from 1.2.x keeps working untouched: the first run after the upgrade takes the browsers it is already registered with as the answer.
- The installer's closing instructions name each chosen browser's extensions page, and say to pick the `extension` folder itself — picking the folder above it is what produces "Manifest file is missing or unreadable".
- README and the site describe browsers rather than Chrome, including where each browser reads the manifest and what each connection error means. The site footer now says when the page was last changed.

### Fixed

- **`config.json` is replaced in one step instead of rewritten in place.** It used to be truncated and then written, so for a sliver of time a reader saw half a file, or none of it, and fell back to the defaults. A hook reading it then skipped a notification. Worse, the popup's own writes are read-modify-write: one landing in that window would save the defaults back, losing the watched agents, the browsers, the order and every setting. With one host per browser now possible, every browser polls the file twice a second and every popup can write it, so the window was worth closing.
- **Two popups can no longer lose each other's change.** A mute from one browser and a reorder from another are serialised by the same kind of lock the hooks use.
- **Reading and writing a file both survive contention on Windows.** Python opens files without `FILE_SHARE_DELETE`, so a rename over a file someone has open is refused, and so is an open while a rename is in flight — and a refused read looked exactly like "no file", which meant the defaults. With one host per browser reading the settings twice a second, both became likely. The settings and the session files now go through one helper that retries either side for up to a second. Windows CI found both.
- **A `config.json` that can't be read is left alone** rather than quietly replaced by the defaults on the next popup click, and the doctor reports it.

## [1.2.2] - 2026-09-21

One fix, for a false "Codex needs you" that timing could trigger. Found by CI on Windows.

### Fixed

- **An already answered Codex permission request no longer raises a false alarm.** Codex asks for permission before it decides whether to grant it itself, so Perturbation waits 5 seconds before saying "Codex needs you", and drops the reminder if the session changed in the meantime. It used to judge that by the session file's modification time. Windows advances file times in steps of about 15.6 ms, and Linux in steps of a few milliseconds, so two writes close together could look like no change at all. The reminder then fired anyway: a "Codex needs you" notification, and an amber lamp until Codex's next event. Every state write now stores a random marker, and the reminder compares the marker instead. In daily use the timing was rarely that tight, but the check no longer depends on it.
- **Session files from earlier versions keep working.** A file without a marker falls back to its modification time until the next write adds one, so upgrading needs no clean-up.

## [1.2.1] - 2026-09-21

Notifications arrive once, and only when they are news, for every agent. Found by testing Claude Code, opencode and Antigravity side by side.

### Fixed

- **opencode never said "is ready".** opencode ends a turn with two events at once, a status change to idle and `session.idle`. The first was recorded as ready without a notification, so the second found nothing new. Both now carry the notice, and whichever is recorded first sends it.
- **Hooks for one agent now take turns.** Some agents run two hooks for one ending at the same moment: opencode's two idle events, Antigravity's `Stop` hook and status line, Qwen Code's permission request and notification. Both read the same old state, so one could hide the other's notification or both could notify. A per-agent lock around read, decide and write now makes the first one notify and the rest find nothing new.
- **The opencode plugin hands events on one at a time, in order.** It used to start one hook per event at once, so a slow hook could record its event after a later one. A hook that hangs is killed after 5 seconds so it can't hold up the queue.
- **Antigravity's status line announces the end of a turn too,** so turning it on no longer silences the `Stop` hook's "is ready".
- **Copilot says "stopped" on an unrecoverable error,** with the error, instead of ending the turn in silence.
- **"Is ready" and "stopped" need work before them.** They go out only when the session was busy or waiting, so a session that starts idle stays quiet.
- Two hooks writing the same session at once no longer share one temporary file.

### Added

- The extension's details page in Chrome links to the website, https://perturbation.tpojka.com, through `homepage_url` in its manifest.

## [1.2.0] - 2026-09-21

The installer's agent picker shows every agent at once.

### Changed

- **All seven agents are listed alike.** The free-tier agents (opencode, Goose, Qwen Code) get the same rows as the pro-tier ones, numbered 5 to 7 after them, so number keys 1-7, the arrow keys and Space reach every agent without first unfolding anything. The `+` row and its key are gone from the default picker; `AgentMenu(..., fold_free=True)` keeps the folded layout available.
- `a` now checks all seven agents, since all seven are shown.
- The adapter guide and the contract docstring describe `TIER` as it now behaves: it orders the list, it no longer hides anything.

## [1.1.0] - 2026-09-20

Three free-tier agents join the four pro-tier ones, and the installer's agent question becomes a picker.

### Added

- **opencode** (`opencode`): a plugin file, `~/.config/opencode/plugins/perturbation.js`, the only JavaScript in the project. It forwards `session.created`, `session.status`, `session.idle`, `session.error`, `session.deleted`, `session.compacted`, `permission.updated`/`permission.asked` and `permission.replied`, plus the `tool.execute.*` hooks, to `perturbation.pyz hook opencode` from a detached process it never awaits; it skips subagent sessions and forgets its sessions when opencode shuts down. Event shapes verified against `@opencode-ai/sdk` 1.18.10 and opencode 1.18.31. Honours `OPENCODE_CONFIG_DIR`.
- **Goose** (`goose`): a plugin directory, `~/.agents/plugins/perturbation/`, with `plugin.json` and `hooks/hooks.json`. Goose names the event in its payload and runs every hook through `sh -c` on every OS, so its command is written for a POSIX shell even on Windows. No permission event, so no waiting state. `doctor` notices `disabledPlugins`. Verified against `crates/goose/src/hooks/mod.rs` and the plugin guide in `aaif-goose/goose`.
- **Qwen Code** (`qwen`): hooks merged into `~/.qwen/settings.json`. Its hooks are Claude-shaped (`hook_event_name`, `session_id`, `cwd`, seconds, exit 2 blocks), with `PermissionRequest` and `Notification`/`permission_prompt` both giving "needs you", `StopFailure` giving "stopped", and a `shell` field that asks for PowerShell on Windows. Verified against `docs/users/features/hooks.md` in `QwenLM/qwen-code`.
- **Tiers.** Every adapter declares `TIER`: `pro` (Claude Code, Codex CLI, Copilot CLI, Antigravity CLI) or `free` (opencode, Goose, Qwen Code).
- **A picker for the agent question.** The arrow keys (or `j`/`k`) move a cursor and **Space** toggles the agent under it; number keys still toggle directly. The free-tier agents stay folded behind one `+` row until one is found on the machine or already watched, or until `+` is pressed, the way opencode's provider picker keeps its long tail behind "Other". Outside a terminal the picker reads whole lines, so pipes and tests keep working.
- **The project name is remembered per session.** Not every event carries it (Goose's `Stop`, opencode's `session.idle`), so the state file keeps the last one seen and the "is ready" title still names the project.
- `Commands.hook(..., shell="sh")` for adapters whose agent runs hooks through a POSIX shell regardless of the OS.
- 161 tests; the opencode plugin is parsed with `node --check` in the tests and by `doctor` when Node is present.

## [1.0.0] - 2026-09-20

The first release. It replaces four shipped projects, one per agent, with one repository, one installer, one native host and one Chrome toolbar button: [Claudication](https://github.com/Tpojka/claudication) 2.1.0 (Claude Code), [Codexalgia](https://github.com/Tpojka/codexalgia) 1.0.0 (Codex CLI), [Copilonidal](https://github.com/Tpojka/copilonidal) 1.0.0 (GitHub Copilot CLI) and [Antigravalgia](https://github.com/Tpojka/antigravalgia) 1.0.0 (Antigravity CLI). Everything those four verified against their agents is carried over; the differences are listed below.

### Added

- **One lamp for every agent.** A single toolbar disc in traffic-light colours: red while any watched agent works, with the number of busy sessions as the badge; amber when nothing works but a session needs you, with that count; green when everything is free; grey when the host isn't connected or nothing is watched. Only one lamp is ever lit, and the fill pattern (solid, dotted, ring, dashed) carries the meaning without colour.
- **A tooltip per agent** on hover, and **a popup** on click with one row per agent: its lamp, state and session count, a switch that mutes its notifications, and drag-to-reorder for the order of the popup and the tooltip. Both write to the installed `config.json` through the native host, so the settings survive.
- **An adapter contract** (`perturbation/agents/base.py`) and a registry. Every agent is one module; the hook handler, host, installer, doctor and migration know none of them by name. `docs/adding-an-agent.md` explains the steps, and `tests/test_contract.py` runs every registered adapter through the same checks.
- **A multi-select installer**: it detects each agent, pre-checks the ones it finds, and lets you toggle them by number. Non-interactive form: `python3 -m perturbation.install 2 --agents claude,codex --no-sound --statusline --migrate`. Agents you uncheck lose their hooks on reinstall.
- **`set agents`, `mute`, `set waiting-as-busy`, `status` and `doctor`** commands. `doctor` checks the installed app and extension versions, the host registration and launcher, and per agent that the config holds our entries, that they point at the installed app, and the agent-specific traps: Claude's `disableAllHooks`, Codex's `[features] hooks = false`, Antigravity's bundle and status line ownership.
- **Migration** from the four predecessors: the installer (and `migrate`) finds their host manifests, data directories and hook entries, lists them, removes them on request, carries over `notifications` and `sound`, and prints the old extension IDs to remove at `chrome://extensions`.
- **Claude Code:** `PreCompact` keeps a session busy and `PostCompact` ends a manual compaction with an "is ready" notification while an automatic one stays busy, so a `/compact` no longer runs for minutes under a green lamp. `StopFailure` ends a turn killed by an API error with a "stopped" notification instead of leaving it red until the damping rule fires. `agent_needs_input` and `elicitation_url_dialog` count as "needs you". The "is ready" notification carries the first line of the last message, as Codexalgia's did.
- **Codex CLI:** the permission grace period is now a deferred update in the shared hook handler (`Update.delay`), so the lamp turns amber only when a request is still unanswered after five seconds. Reinstalls rewrite hooks in place, as before, and the installer says when the file was unchanged so the trust you gave survives.
- **Copilot CLI and Antigravity CLI:** ported as shipped, on the shared contract.
- **Damping:** a waiting session with no activity for 60 minutes counts as ready (`PERTURBATION_WAITING_STALE_SECONDS`), alongside the 15-minute busy rule and the 24-hour session rule.
- **One hardened hook command everywhere** (`|| true`, `; exit 0`), because one codebase now feeds four agents and Copilot, Claude and Antigravity all punish a failing hook. Every test that runs the command does so with the app present and deleted.
- A 128-test unittest suite, CI on macOS, Ubuntu and Windows with Python 3.9 and latest (which also parses the extension scripts with Node), the landing page in `site/`, and the project brief in `docs/`.

### Changed from the predecessors

- The state tree is `<data>/sessions/<agent>/<session>`; the host message has a `type`, `overall`, `busy_sessions`, `waiting_sessions` and an `agents` array, already in the user's order.
- `waiting` is a third visible state. The predecessors folded it into ready (Copilonidal, Antigravalgia) or busy (Codexalgia). `set waiting-as-busy on` restores the two-state view.
- Notifications are sent only when a session's stored state changes, for every agent. The predecessors notified on every qualifying event.
- Its own identifiers: native host `com.tpojka.perturbation`, extension ID `jbibmafopagpblieglanmabkegglkpgo`, data directory `Perturbation`, app `perturbation.pyz`, config marker `perturbation.pyz`, env vars `PERTURBATION_*`.

[Unreleased]: https://github.com/Tpojka/perturbation/compare/v1.3.2...HEAD
[1.3.2]: https://github.com/Tpojka/perturbation/releases/tag/v1.3.2
[1.3.1]: https://github.com/Tpojka/perturbation/releases/tag/v1.3.1
[1.3.0]: https://github.com/Tpojka/perturbation/releases/tag/v1.3.0
[1.2.2]: https://github.com/Tpojka/perturbation/releases/tag/v1.2.2
[1.2.1]: https://github.com/Tpojka/perturbation/releases/tag/v1.2.1
[1.2.0]: https://github.com/Tpojka/perturbation/releases/tag/v1.2.0
[1.1.0]: https://github.com/Tpojka/perturbation/releases/tag/v1.1.0
[1.0.0]: https://github.com/Tpojka/perturbation/releases/tag/v1.0.0
