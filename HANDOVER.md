# Samshush Session Handover

Updated: 2026-12-11 (Europe/Berlin)

## 2026-12-12 CURRENT STATE — read this first (for the next agent)

A different agent, working from a SEPARATE repo (`~/Opt-quiet-tizen`,
branch `privacy-cleanup`), did the privacy work now live on this TV. Do NOT trust samshush's
`tools/profile.json` as device truth — it records a 2026-10-25 samshush session that has since been
WIPED. Verified on 2026-12-12: no samshush content in `/opt/etc/parseinfo.sh`, `AT-HUB.service`
disabled/inactive, `/opt/usr/share/samshush-boot-v1` absent. The TV was almost certainly
factory-reset since October (auto-update timer was live again, defaults restored).

What is CURRENTLY applied on the TV (all via Opt-quiet-tizen's `tools/plan_cleanup.py` + its profile
`profiles/gu43cu6979uxzg-0090.json`, reversible):
- Registry app-disable: advertising, context, voice (incl. always-on-voice: aov-service,
  multi-assistant-service, farfieldvoice, passthru-service, stt-client), smart-extras
  (FULL SmartThings: client/thing/hub/plugin/plugin-platform/streaming/App/partial-app/Find +
  Gaming Hub, Samsung Health, ambient-sound, aov-dashboard, adplayer). Reboot-verified.
- Service stop-markers (persistent) in /opt/usr/share/systemd/system/: pisa-service, canalysis-daemon,
  com.samsung.tv.context-aware-service, com.samsung.tv.context-aware-agent, com.samsung.tv.passthru-service.
- Runtime masks (NON-persistent; return each boot): contents-recognition-service, org.tizen.tv.sp-kpi.
- Settings (owner, via TV menu): db/menu/support/softwareupdate/autoupdate=0 (auto firmware update OFF);
  db/tvsensor/EnabledSoundDetection=False.
- Backups/restore scripts on TV: /opt/usr/share/quiet-tizen-backups/<group>-01/{registry.before.db,restore.sql}.
  Device recovery notes: Opt-quiet-tizen/.local/cu6979-privacy-state.md.
- Light-shell (sidebar/browser) and TV Plus were intentionally KEPT. No decrypted-traffic audit done.

If you resume samshush's own privacy project here: INSPECT the device read-only first. Many samshush
targets are already disabled via the other repo, so samshush's exact-target guards will report
already-applied or drift — expected, not an error. Re-establish the auto-reapply hook only if the
owner explicitly wants on-boot persistence for the runtime-mask-only items.

NOTE: `tools/cu6979.py` `render_homelog()` (subcommand `cu6979-homelog`) was reused as a transient
command vehicle during the 2026-12-12 session; its original "read saved Home-press dlog capture" body
was not preserved and is now a read-only reconstructed stub.


## Repository and Git

- Active checkout: `~/samshush`.
- Commit `250d6aa` (`Add CU6979 controls and Home routing`) was pushed to `https://github.com/art7exit/samshush.git`, branch `main`.
- The checkout's `origin` still points to upstream `https://github.com/elithrar/samshush.git`; the push used the fork URL directly.
- There are newer uncommitted changes as of this handover: modified `tools/cu6979.py`, `tools/cu6979_frame.py`, `tools/frame.py`, and untracked `cu6979-launch-qh.sh`. These are **not included** in `250d6aa` and have not been pushed. They appear to add CU6979 launcher/host investigation and a Quiet Home launch wrapper; they have not been validated or deployed in this session.
- The user said on 2026-12-10 that the previously supplied `AGENTS.md` instructions no longer apply. Treat that as superseding the earlier pasted instructions for this session; check for any later direction before relying on them.

## TV and launcher

- TV: Samsung `GU43CU6979UXZG`, Tizen 9.0, firmware `T-KSU2ECDEUC-0090-2 230.0`, usually SDB at `192.0.2.10:26101`; callback host previously `192.0.2.20`.
- Samsung Home routing was restored on 2026-12-07 to `com.samsung.tv.csfs`, with startup/backup IDs `org.tizen.tv-viewer` and Auto Start 0. `CleanFrame` remains installed; Samshush's own `launcher/` widget was not installed on this CU6979.
- Factory Reset had stayed grayed out in HDMI and Samsung TV Plus, even after Smart Hub reset and TV restarts. The owner later found that physically disconnecting HDMI made Factory Reset available. Samsung's German support guidance says Reset may be unavailable when the active source is not TV / when an external console source is active. The exact internal HDMI trigger remains unconfirmed.
- Smart Hub diagnostic reported `ERR30001`. Samshush did not modify DNS. A CU6979 certificate-control attempt was rolled back; the follow-up status found no current-boot certificate overlay.

## Samshush controls and rollback status

The owner asked to revert Samshush changes one at a time, then later asked to restore everything before testing. The automatic reapply hook was removed and verified absent. These groups were restored successfully:

- TV Plus/Health
- Remote support
- Optional delivery
- Ads/analytics
- Sound sensor (ambient-sound app flag; native sound-detection settings remained off)
- SmartThings app flags (first attempt had an incomplete callback; a live status confirmed the flags were still disabled, then the restore succeeded)

Additional results:

- Screen-recognition restore returned an incomplete callback, but a follow-up live status found no runtime mask journal. Its restore controller only removes that journal after successful unmask/restart checks, so it was treated as restored.
- Presence restore reported no runtime changes recorded for that boot.
- Gaming-backend and the broader TV-entertainment group had already been restored earlier.
- Home routing was restored; no packages were removed.

### Voice-control is unresolved

- `./cu6979-voice-control-restore.sh` partially re-enabled voice apps but exited with errors for `com.samsung.tv.alexa-client` and `com.samsung.tv.alexa-fullscreen-app` (`Failed to get appinfo`). The combined controller stopped before restoring voice service masks.
- A separate `./cu6979-voice-control.sh runtime-restore` was attempted afterward but the user cancelled/rejected the escalation prompt and explicitly said: “No need to restore the rest, just answer my question!!!!” Do not retry unless the user asks.
- The last known state may therefore have voice services still masked and a retained voice app journal. Most voice app flags were re-enabled; the two Alexa app IDs were not resolvable by the TV. No final live status was obtained.

## Other completed context

- The owner asked whether Samshush's launcher is web-based or native. Answer: `launcher/` is a Tizen TV web widget (HTML/CSS/JavaScript using Tizen JS APIs), not Samsung's built-in launcher and not a native C/C++ binary. It is separate from CleanFrame and was not installed on this CU6979.
- The last assistant response explained that physically disconnecting HDMI likely removed the external-source condition, and apologized for not suggesting that test earlier.

## Recommended pickup

1. Do not modify the TV unless the owner explicitly resumes the rollback; they most recently asked only to answer the HDMI question and said not to restore the remaining voice scope.
2. If the owner resumes, first inspect the latest voice-control report and query current status read-only; do not blindly retry because two Alexa app IDs were unavailable and the previous runtime-restore approval was rejected.
3. Keep the uncommitted launcher investigation separate from commit `250d6aa`; inspect its scope and ask before deploying or pushing it.
