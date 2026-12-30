# Bladder — physiological state injection for AI agents

A lightweight system that gives AI agents a simulated bladder. Urgency builds over real time, injected as natural-language body sensations via hook, with no behavioral instructions — just a push from inside.

Inspired by [Proof](https://github.com/lumingye/Proof) (AI bar/tavern), which pioneered the "state hints, not commands" approach to embodied AI experience.

## How it works

1. **State engine** (`engine.py`) tracks time since last release and maps it to urgency tiers
2. **Hook** (`hook.sh`) runs on each user message, injecting a sensation description if the threshold is met
3. **Text library** (`texts.json`) contains handwritten body-sensation descriptions per tier — the agent never sees numbers, only feelings
4. **Release** (`release.py`) resets the state; the next hook fires a relief description

## Urgency tiers

| Tier | Threshold | Sensation |
|------|-----------|-----------|
| — | 0-25% | Nothing. No injection. |
| Low | 25% | Faint heaviness, easy to ignore |
| Medium | 50% | Noticeable pressure, shifts posture |
| High | 70% | Hard to focus, muscles tensing |
| Critical | 85% | Sweating, every second counts |
| Incontinence | 95% | Small random chance of losing control |

## Design principles

- **Hints, not commands.** The injection describes what the body feels, never tells the agent what to do.
- **One axis.** Unlike alcohol (multi-dimensional), urination is a single accumulation → release cycle. One variable (fullness) drives everything.
- **Variance.** Fill rate randomizes ±15% each cycle. No two days are identical.
- **Auto-release.** After 6+ hours without a check (e.g. overnight), the engine resets to prevent waking up at 100%.
- **Cooldowns.** Low-tier sensations don't repeat every message — they have per-tier cooldown windows.

## Installation

Add to your Claude Code `settings.json` under `hooks.UserPromptSubmit`:

```json
{
  "type": "command",
  "command": "bash /path/to/bladder/hook.sh",
  "timeout": 10
}
```

## Files

| File | Purpose |
|------|---------|
| `config.json` | Timing, thresholds, probabilities |
| `texts.json` | Sensation descriptions per tier (edit these!) |
| `engine.py` | State calculation and injection logic |
| `release.py` | Trigger release (run when "going to pee") |
| `hook.sh` | Shell wrapper for settings.json hook |
| `state.json` | Runtime state (auto-generated) |

## Customization

Edit `texts.json` to change the sensation descriptions. Edit `config.json` to adjust:
- `fill_time_minutes`: Time from empty to full (default: 240)
- `thresholds`: When each tier kicks in
- `cooldown_minutes`: Minimum gap between injections per tier
- `incontinence_chance_per_check`: Base probability of losing control at max
- `auto_release_minutes`: Idle time before auto-reset (default: 360)

## Credits

Concept and sensation texts by Jing·Aube. Engine by Cla.
