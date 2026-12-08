# Notices

Google Cast for Home Assistant, delivery health fork (ha_int_Gcast)
Copyright 2026 trooperthorn

This project is licensed under the Apache License 2.0 (see LICENSE).

Paths in this notice are relative to the root of the repository
https://github.com/trooperthorn/ha_int_Gcast. Identical copies of LICENSE and
of this notice are kept in `custom_components/cast/`, so that both ship in the
release archive `cast.zip`, which is the folder HACS installs.

This project contains code derived from:

- **Home Assistant Core** (Apache License 2.0), Copyright Home Assistant Core
  contributors (@emontnemery, code owner of the `cast` integration, and
  others). https://github.com/home-assistant/core, release `2026.9.2`
  (commit `33c3e0cca60e73a8c4970ee677d75b8bc6464cdf`). Home Assistant Core
  ships no NOTICE file. The paths that derive from it are listed below.
  - `custom_components/cast/__init__.py`, `config_flow.py`, `const.py`,
    `discovery.py`, `helpers.py`, `home_assistant_cast.py`,
    `media_player.py`, `services.yaml`, `icons.json`, `manifest.json`, and
    `strings.json` derive from `homeassistant/components/cast/`. All of them
    were modified in this repository. `config_flow.py` and
    `home_assistant_cast.py` follow release `2026.10.0` in using `probatio`,
    and `media_player.py` follows release `2026.12.0` in passing device
    connections to the `DeviceInfo` constructor.
  - `custom_components/cast/translations/en.json` is the modified
    `strings.json` with its key references resolved, including one common
    string from Home Assistant Core's `homeassistant/strings.json`.
  - `tests/conftest.py`, `tests/test_config_flow.py`, `tests/test_helpers.py`,
    `tests/test_home_assistant_cast.py`, and `tests/test_media_player.py`
    derive from `tests/components/cast/` and were modified to run against
    this custom component. The TTS cache fixtures in `tests/conftest.py` are
    adapted from `tests/components/tts/common.py` and
    `tests/components/conftest.py`.
  - `tests/__init__.py` and the playlist fixtures in `tests/fixtures/` are
    unmodified copies from `tests/components/cast/`.
  - `tests/media_player_common.py` is a copy of
    `tests/components/media_player/common.py` that differs only by its
    attribution header.
  - The files in `tests/fixtures/media/` are unmodified copies from
    `tests/testing_config/media/`.

Modified Python and YAML files carry a header that names the upstream file
and states that it was changed. JSON files cannot carry comments, so this file
records that `icons.json`, `manifest.json`, `strings.json`, and
`translations/en.json` were modified. Edits to inherited files are recorded in
full in the git history, and CHANGELOG.md lists them under "Divergence from
upstream". UPSTREAM.md records the fork point and the sync procedure.

## Brand images

The images in `custom_components/cast/brand/` (`icon.png`, `icon@2x.png`, and
`logo.png`) show the Cast symbol with a check mark, and the logo adds the
words "Cast health". They are not covered by the Apache License 2.0 of this
project. Google Cast is a trademark of Google LLC, and this project uses the
symbol only to identify the Cast devices the integration works with. This
project is not affiliated with or endorsed by Google.
