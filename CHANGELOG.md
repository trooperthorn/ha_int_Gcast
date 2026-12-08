# Changelog

Versions are calendar versions `YYYY.MM.DD.N`; tags carry no prefix. A merge
to `main` publishes the release; see `docs/operations.md`.

## Unreleased

- The project is relicensed from MIT to the Apache License 2.0, the licence
  of the Home Assistant Core code it is derived from. Releases up to and
  including 2026.12.07.1 shipped under the MIT LICENSE; the Apache License
  2.0 applies from the next release onward. NOTICE.md names the upstream
  sources and the brand image carve-out. Modified upstream Python and YAML
  files carry a header saying that they were changed, and NOTICE.md records
  the modified JSON files. LICENSE and NOTICE.md are also kept in
  `custom_components/cast/`, so the release archive now includes them, and a
  test keeps those copies identical to the root files.
- The media player passes its MAC connection to the `DeviceInfo` constructor
  instead of setting it by key, which Home Assistant Core 2026.12 deprecates.
- Development and CI run on Home Assistant Core 2026.12.0 with
  `pytest-homeassistant` 2026.12.0, the harness core now publishes under its
  own version number. It replaces `pytest-homeassistant-custom-component`,
  whose last release (0.13.375) pins core 2026.10.4. CI fails unless both
  packages are at 2026.12.0 and Python is 3.14.2 or later, which core
  2026.12 requires.
- `homeassistant-stubs` is no longer a dev requirement: its final release,
  2026.10.0, is deprecated and contains no stubs, so mypy already read the
  type information core ships.
- The minimum Home Assistant version in `hacs.json` and the README badge is
  2026.12.0.
- The Security workflow installs bandit 1.9.4. Bandit 1.8.6 failed on every
  file under Python 3.14 and still exited 0, so the job scanned nothing.
- The cloud URL test fakes `async_remote_ui_urls`, the list of remote UI
  URLs that `get_url` reads in core 2026.12.0.
- Renaming the entity_id of a cast media player or of one of the fork's
  sensors now happens in place. Until 2027.11 core removes and re-adds an
  entity of a custom integration whose class does not implement
  `async_entity_id_changed`. For the media player that disconnected the
  Chromecast, left it unavailable until it reconnected, and dropped its
  uuid from the set discovery checks, so the next unload logged a
  `KeyError` while removing the entity.
- The manifest declares `categories` (`media_entertainment.tv_streaming`,
  `media_entertainment.speakers_audio`) and `connectivity` (`network`), the
  values in core cast's 2026.12.0 manifest.
- The README keeps its badges and install steps off the Marketplace page
  with `ha-marketplace:exclude` markers. The install steps in the README
  and `docs/operations.md` use the Marketplace, which replaces HACS from
  Home Assistant 2026.11; Home Assistant blocks the HACS integration from
  that release on.
- HACS validation no longer skips the `license` check off `main`.
- The probe view answers a token containing non-ASCII characters (for example
  `/api/cast/probe/%C3%A9.wav`) with 404. It used to raise `TypeError` from
  `secrets.compare_digest`, so any client that could reach the HTTP port got
  a 500 and wrote a traceback to the Home Assistant log with every request.

## 2026.09.22.4

- Per-device URL override (`url_overrides` in the entry options, edited
  through the options flow: tick "Edit per-device URL overrides next"
  under Delivery health). Home Assistant URLs sent to that device from
  `tts.speak`, `cast.announce`, `play_media`, and the probe are re-based
  onto the override; `url_source` reads `override`, the outcome sensor
  carries `url_override`, diagnostics list every override. Third-party
  URLs are untouched; invalid overrides are logged and ignored.
- Sensors refresh their attributes whenever the entry options change.

## 2026.09.22.3

First live log review (El Rancho Assist, 2026-09-22 11:45 to 12:00):

- A device with no Cast channel at all (the Master Google mini, which
  pychromecast could not connect to on 8009 for the whole window) stayed at
  `unknown` because the probe skipped unavailable devices silently. The
  probe now records `unreachable` for them, and a new self-resolving repair
  issue `cast_device_unreachable` is raised after two consecutive
  `unreachable` outcomes, naming the host and the 8009 check.
- `RequestFailed` from pychromecast covers both "message not sent" and
  "device answered LAUNCH_ERROR". The Media Closet speaker was answering
  within half a second and being reported `unreachable`. When the entity is
  connected the outcome is now `fetch_failed` with the receiver's last
  launch failure (`reason=... app_id=...`) in the error text.

## 2026.09.22.2

- Harness and stubs moved to core 2026.9.3 (Dependabot bumps merged).
- Entry unload removes the discovery stop listener from the executor and
  clears the browser before the blocking stop, fixing a race with the
  Home Assistant stop event (`release unlocked lock`).
- Dependabot: codeql-action 4.38.1, hassfest action refreshed, ruff 0.16.8.

## 2026.09.22.1

### WP0, fork hygiene and provenance

- Forked `homeassistant/components/cast` verbatim from core tag `2026.9.2`
  (`33c3e0cca60e`); provenance and sync procedure in `UPSTREAM.md`.
- Ported core's 88 cast tests to `pytest-homeassistant-custom-component`
  and added a load test.
- Added the release and security baseline: ruff, strict mypy, pytest with
  coverage, hassfest and HACS validation, CodeQL and bandit, merge-to-main
  releases with SBOM, checksums, and attestations.

### WP1, failure becomes state

- New `health.py`: a delivery ledger keyed on the content id we requested,
  the closed outcome vocabulary (`ok`, `fetch_failed`, `unreachable`,
  `timeout`, `template_error`, `skipped_busy`, `unknown`), a 30 s
  state-transition timer, and structured debug logging of every decision.
- New `sensor.py`: `sensor.<device>_tts_outcome` (enum, with the evidence
  as attributes) and `sensor.<device>_last_tts_success` (timestamp, restored
  across restarts) on every cast device.
- Event `cast_delivery_result` fired for every resolved record.
- Every `quick_play` call runs behind a 45 s watchdog; an expiry records
  `timeout` and raises a translated error.
- `async_unload_entry` added; discovery stops and the lock is released on
  unload.
- Strict typing across the inherited files; mypy strict is a required check.
- 16 new tests, including `test_mdns_visible_but_unreachable`,
  `test_timeout_not_recorded_as_success`,
  `test_stale_metadata_not_treated_as_confirmation`, and the watchdog test.

### WP2, active reachability probing

- New `coordinator.py`: probes every idle audio device on a configurable
  interval (default 300 s, floor 60 s) off the coordinator's critical path,
  behind a 20 s watchdog, with a per-device circuit breaker (two consecutive
  timeouts, exponential backoff capped at one hour) and a `skipped_busy`
  outcome that never interrupts playback.
- New `probe.py`: an unauthenticated view serving a quarter second of
  silence under a per-start token, played through the same URL selection as
  TTS.
- Options section "Delivery health": `probe_enabled`, `probe_interval`,
  `group_probe_enabled` (pychromecast #1197), `probe_video_devices` (off, CEC).
- The entry update listener now lives in `async_setup_entry` and is removed
  on unload, so reloads do not accumulate listeners.
- 14 new tests, including `test_hung_device_does_not_block_others` and
  `test_circuit_breaker_opens`.

### WP3, topology and subnet awareness

- New `topology.py`: group leader IP, uuid, advertised port, and members
  from the multizone manager; adapter-based subnet placement; leader moves
  logged.
- `sensor.<group>_leader` on configured groups with `leader_uuid`,
  `member_uuids`, `member_ips`, `subnets`, `members_span_subnets`,
  `advertised_port`, `is_dynamic_group`.
- `subnet_mismatch` on every outcome sensor; a mismatch never changes the
  outcome.
- Group probing stays independently switchable (`group_probe_enabled`).
- 6 new tests including `test_leader_migration_detected` (inside
  `test_group_leader_sensor_and_subnets`).

### WP4, diagnostics, repairs, and registry hygiene

- New `issues.py` and `repairs.py`: five self-resolving repair issues
  (`tts_fetch_failed`, `internal_url_automatic_multihomed`,
  `cast_group_spans_subnets`, `stale_cast_device` with a removal fix flow,
  `tts_template_error`), each naming the device and the next action, with
  discovery timestamps persisted in `.storage/cast.health`.
- New `diagnostics.py`: URLs with adapter and pinning, every device's
  outcome and placement, groups, the last 50 ledger records, registry
  devices without discovery, probe decisions, active issues; external URL
  and user id redacted.
- New `cast.announce` action (`services.py`, `CastMediaPlayerEntity.async_announce`):
  renders the message template itself so a failure is a `template_error`
  outcome and issue; tracks the delivery as `source=announce`.
- `icons.json` entity icons per outcome; `quality_scale.yaml` with every
  rule marked done or exempt with a reason.
- 10 new tests including `test_repair_autoresolves` behavior for every
  issue and the stale device fix flow over the repairs HTTP API.

### WP5, documentation and release tooling

- `README.md`, `docs/troubleshooting.md` (from "the speaker said nothing"
  to a cause using only the fork's entities and diagnostics),
  `docs/operations.md`, `docs/README.md`, `THREAT-MODEL.md`.
- Blueprint `blueprints/automation/trooperthorn/cast_delivery_alert.yaml`
  turning `cast_delivery_result` failures into notifications.
- Release tooling: CalVer `YYYY.MM.DD.N` with no tag prefix, manifest and
  tag bumped in lockstep by `scripts/set_version.py`, validated by
  `scripts/build_release_artifacts.py`; HACS installs `cast.zip` from the
  GitHub Release with SBOM, checksums, and attestations.
- `network` added to `after_dependencies` (hassfest).

### Divergence from upstream

Inherited files edited by the fork, so an upstream reconciliation knows
where to look:

- `manifest.json`: `codeowners`, `documentation`, `issue_tracker`, `version`.
- `__init__.py`: `Platform.SENSOR`, `ledger`, `added_health_devices`, and
  `unsub_discovery_stop` on `CastRuntimeData`, `async_unload_entry`.
- `const.py`: fork constants appended.
- `discovery.py`: type annotations, ledger identity update on discovery,
  `stop_internal_discovery`.
- `helpers.py`: type annotations, three `# noqa: SLF001` comments removed, and
  `HaZeroconf` imported from `homeassistant.components.zeroconf.models`.
- `media_player.py`: type annotations, no-op callback stubs on `CastDevice`,
  the `_ledger` property, ledger calls in `new_media_status` and
  `load_media_failed`, `_async_quick_play_tracked` replacing the two direct
  `quick_play` executor calls.
- `config_flow.py`: the "Delivery health" options section, stored in
  `entry.options`, and the `url_overrides` step.
- `media_player.py`: `_apply_url_override` after `async_process_play_media_url`.
- `discovery.py`: the update listener registration moved to `__init__.py`;
  `config_entry_updated` also applies probe options.
- `strings.json`: `entity` block, `options` health section, and the
  `request_watchdog` and `probe_watchdog` exceptions.
- Import order follows this repository's ruff configuration.
- `services.yaml`: the `announce` action is appended after `show_lovelace_view`.
- `icons.json`: an icon for the `announce` action and an `entity` block with
  the sensor icons.
- `config_flow.py` and `home_assistant_cast.py`: `voluptuous` is replaced by
  `probatio`, as core 2026.10.0 does.
- `__init__.py` and `media_player.py`: `media_player` names are imported from
  the submodules that define them (`browse_media`, `const`, `errors`).
- `media_player.py`: the `api_error` type parameters are renamed, browse media
  extends children with `result.children or []`, and the MAC connection is
  passed to the `DeviceInfo` constructor.
- Each inherited Python and YAML file carries a provenance header naming its
  upstream file and the Apache License 2.0.
- `media_player.py`: `async_entity_id_changed` on `CastMediaPlayerEntity`,
  which re-keys the log prefix and the ledger record. Core cast has no such
  hook because core changes the entity_id of its own integrations'
  entities in place.
