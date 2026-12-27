# Desk lamp rhythm

[中文说明](README.zh-CN.md)

A Home Assistant automation blueprint for motion-triggered desk lamp brightness. Inspired by a Xiaomi desk lamp setup, it combines sun elevation with a smooth daily curve. It changes brightness while your lamp is already on and leaves its color settings alone.

## Install the blueprint

1. Copy `blueprints/automation/desk_lamp_rhythm.yaml` into your Home Assistant configuration directory under `blueprints/automation/ha-desk-lamp-rhythm/`.
2. Reload automations. Open **Settings > Automations & scenes > Blueprints** and create an automation from **Desk lamp rhythm**.
3. Select your lamp and three motion-with-illuminance binary sensors. Each sensor must change from `off` to `on` for its condition. Use below 50 lux, below 200 lux, and above 500 lux respectively.
4. Create a dedicated timer helper and select it. The automation starts it for 30 minutes after a manual brightness change.
5. Select an enable switch and a sleep-mode switch. Either a switch or an input boolean works. Enable brightness control and turn sleep mode off.
6. Turn the lamp on above 5% brightness. Trigger one sensor and inspect the automation trace.

The blueprint uses the current `triggers` and `actions` YAML syntax. Use a current Home Assistant release. No minimum version or complete Home Assistant schema validation has been established here.

## Understand the behavior

| Input event | Brightness range |
| --- | --- |
| Motion below 50 lux | 30–80% |
| Motion below 200 lux | 20–55% |
| Motion above 500 lux | 8–15% |

Sun elevation blends the daytime target with the middle target. A separate smooth clock curve blends that result with the overnight minimum. If sun elevation is unavailable, a clock-based daylight estimate takes its place. These are comfort presets, not medical recommendations.

The rule waits two seconds before selecting a target. A dark event takes precedence over a dim event when the dark sensor changed within four seconds. The 200–500 lux gap produces no adjustment. Targets are recalculated on sensor events, without a periodic trigger or automatic resumption when the timer expires.

A change of at least four percentage points runs through five steps, one second apart. Each step checks the timer, lamp state, enable switch, sleep switch, and current brightness. The rule does not turn an off lamp on. Brightness at 13/255 or lower is protected.

Manual brightness detection uses Home Assistant context. A brightness change between two `on` states with no parent context starts the timer. Integration context behavior varies. Verify that your lamp reports automation changes with a parent context, or its own ramp may start the hold. Use a separate timer for each lamp. Avoid another controller writing brightness at the same time.

## Check the package offline

Run these commands in the project directory.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python tests.py
```

The checks parse blueprint inputs and Jinja templates, evaluate 12,960 target values, check overlap precedence, and inspect ramp guards. They use synthetic data and never connect to Home Assistant or a lamp.

The target calculation comes from a setup verified in Home Assistant. This exported blueprint has only offline checks. Its import and device behavior have not been tested on hardware. Confirm brightness support, sensor semantics, and context behavior on your own integration. This package contains no telemetry, credentials, or device identifiers.

If this helps your setup, star the project and follow [@appleandtesla on X](https://x.com/appleandtesla) for updates.

[X · @appleandtesla](https://x.com/appleandtesla) · [Website](https://www.rikustar.com/)
