# Publishing to the Chrome Web Store

Everything the store asks for, ready to paste. Nothing here changes `extension/`: the store ZIP is built from it.

| File | What it is for |
| --- | --- |
| `pack.py` | builds the ZIP to upload, `dist/perturbation-<version>-webstore.zip` |
| `screenshot-1.png` | screenshot, 1280×800 (at least one is required) |
| `promo-small.png` | small promo tile, 440×280 (required) |
| `../extension/icons/lamp-green-128.png` | store icon, 128×128 (required) |

The screenshot is the real popup (`popup.css`, `popup.js`) rendered with sample status in the shape the host sends.

## Before the first upload

- A Chrome Web Store developer account: the one-time registration fee, a verified contact email, and the trader or non-trader declaration.
- The manifest `description` must be at most 132 characters, because the store shows it as the listing summary. `pack.py` stops with an error until it is.

## 1. The extension ID

The native host accepts exactly one extension: `allowed_origins` is `chrome-extension://jbibmafopagpblieglanmabkegglkpgo/` (`EXTENSION_ID` in `perturbation/__init__.py`). A store-installed copy with any other ID gets "Access to the specified native messaging host is forbidden", and its lamp stays grey.

The store fixes an item's ID at its first upload, and it never changes after that. There are two ways to handle that:

**A. Try to keep the ID.** Build a first-upload ZIP that also holds the private key as `key.pem`:

```sh
python3 webstore/pack.py --key-pem perturbation-extension.pem
```

`pack.py` checks that the `.pem` is the private half of the manifest `key` before it writes `dist/perturbation-<version>-webstore-first-upload.zip`. In the past the store read `key.pem` and derived the item's ID from it. Google no longer documents this, and reports since 2023 are mixed, so check the result before you submit anything:

1. Upload that ZIP as a new item, and do **not** submit it for review.
2. Compare the Item ID the dashboard shows with `jbibmafopagpblieglanmabkegglkpgo`.
3. If they match, delete the first-upload ZIP. Every later upload uses the plain ZIP, without `key.pem`.
4. If they differ, the store ignored the key, and that draft's package may still contain it. Delete the draft item without ever publishing it, and follow B.

**B. Accept the store's ID.** Upload the plain ZIP (`python3 webstore/pack.py`). The store version then has a new ID, and the host refuses it until the installer allows that ID as well. That is a code change, which is not made here: `host_manifest` in `perturbation/install/system.py`, the origin check in `perturbation/install/doctor.py`, and a release of the installer. Load unpacked keeps `jbibmafopagpblieglanmabkegglkpgo`, so both IDs would have to be allowed.

## 2. Package

Upload the ZIP. The store takes the title and summary from the manifest.

## 3. Store listing

| Field | Value |
| --- | --- |
| Category | Developer Tools |
| Language | English |
| Store icon | `extension/icons/lamp-green-128.png` |
| Screenshots | `webstore/screenshot-1.png` |
| Small promo tile | `webstore/promo-small.png` |
| Official URL | `https://perturbation.tpojka.com` (optional, needs the domain verified in Search Console) |
| Homepage URL | `https://perturbation.tpojka.com` |
| Support URL | `https://github.com/Tpojka/perturbation/issues` |

Description:

```text
Perturbation puts one lamp in the browser toolbar for every AI coding agent on your computer, so a glance tells you whether any agent is busy and whether one is waiting for you.

● Red, with a number: at least one agent is working. The badge counts the busy sessions.
● Amber, with a number: nothing is working, but a session is waiting for a permission or an answer.
● Green: every watched agent is free.
● Grey: the Perturbation host isn't connected, or no agent is watched.

Only one lamp is ever lit, and the fill pattern carries the meaning on its own: solid is busy, dotted needs you, a ring is free, dashes are disconnected. Hover over the lamp for a per-agent summary. Click it for one row per agent, with a switch that mutes that agent's desktop notifications, and drag the rows into the order you want.

Watches Claude Code, Codex CLI, GitHub Copilot CLI, Antigravity CLI, opencode, Goose and Qwen Code.

REQUIRES THE FREE PERTURBATION INSTALLER
The extension cannot see your agents by itself. A small open-source program, installed separately from https://perturbation.tpojka.com (macOS, Ubuntu/Linux and Windows, Python 3.9 or newer), adds hooks to the agents you choose and reports their state to the extension through native messaging. Without it the lamp stays grey.

PRIVACY
Everything stays on your computer. The extension talks only to the local Perturbation host. It makes no network requests, reads no web pages, and collects or shares nothing. The latest status is kept in the browser's session storage, which is cleared when the browser closes.

Perturbation is an independent open-source project under the MIT licence, not affiliated with the makers of these agents: https://github.com/Tpojka/perturbation
```

## 4. Privacy practices

Single purpose:

```text
Shows in the toolbar whether the AI coding agents on this computer are working, waiting for the user, or free, using the status reported by the locally installed Perturbation host.
```

Permission justifications:

| Permission | Justification |
| --- | --- |
| `nativeMessaging` | The agents' status comes from the Perturbation host, a local program the user installs separately. The extension keeps one native-messaging connection to it (com.tpojka.perturbation) to receive status updates, and to send the mute and order choices the user makes in the popup. |
| `alarms` | A 30-second alarm reconnects to the local host after it restarts or crashes, so the lamp recovers without the user reloading the extension. |
| `storage` | The latest status is written to chrome.storage.session, which lives in memory and is cleared when the browser closes. Nothing is synced or sent anywhere. |

There are no host permissions and no content scripts.

Remote code: **No, I am not using remote code.** All JavaScript is in the package.

Data usage: tick none of the categories, then tick all three certifications. The extension handles only agent state (busy, waiting or free, and session counts) that the local host sends.

Privacy policy URL: not needed when no category is ticked. If the dashboard asks for one anyway, the PRIVACY paragraph of the description is the whole policy: put it on the site and give that URL.

## 5. Distribution

Free, public, all regions. Then **Submit for review**.

## Every later release

After the version bump in the release checklist, run `python3 webstore/pack.py`, upload the ZIP under **Package → Upload new package**, and submit it. The store accepts only a higher `version` than the one it has.
