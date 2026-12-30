#!/usr/bin/env python3
"""Bladder state engine. Called by hook.sh on each UserPromptSubmit."""

import json
import os
import random
import time
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(DIR, "state.json")
CONFIG_FILE = os.path.join(DIR, "config.json")
TEXTS_FILE = os.path.join(DIR, "texts.json")

def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default

def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)

def get_volume(state, config):
    now = time.time()
    elapsed_min = (now - state["last_release_time"]) / 60.0
    fill_time = config["fill_time_minutes"]
    variance = config.get("fill_rate_variance", 0.15)
    rate_factor = state.get("rate_factor", 1.0)
    volume = (elapsed_min / fill_time) * 100.0 * rate_factor
    return min(volume, 100.0)

def get_tier(volume, thresholds):
    if volume >= thresholds["incontinence"]:
        return "incontinence_risk"
    elif volume >= thresholds["critical"]:
        return "critical"
    elif volume >= thresholds["high"]:
        return "high"
    elif volume >= thresholds["medium"]:
        return "medium"
    elif volume >= thresholds["low"]:
        return "low"
    return None

def should_inject(state, tier, config):
    if tier is None:
        return False
    if tier == "incontinence_risk":
        return True
    if tier == "critical":
        return True
    cooldown = config["cooldown_minutes"].get(tier, 10) * 60
    last_time = state.get("last_injection_time", 0)
    return (time.time() - last_time) >= cooldown

def check_incontinence(volume, config):
    if volume < config["thresholds"]["incontinence"]:
        return False
    overflow = volume - config["thresholds"]["incontinence"]
    max_overflow = 100 - config["thresholds"]["incontinence"]
    base_chance = config.get("incontinence_chance_per_check", 0.05)
    chance = base_chance + (overflow / max_overflow) * 0.3
    return random.random() < chance

def main():
    config = load_json(CONFIG_FILE, {
        "fill_time_minutes": 240,
        "thresholds": {"low": 25, "medium": 50, "high": 70, "critical": 85, "incontinence": 95},
        "cooldown_minutes": {"low": 20, "medium": 10, "high": 5, "critical": 0},
        "incontinence_chance_per_check": 0.05,
        "fill_rate_variance": 0.15
    })

    default_state = {
        "last_release_time": time.time(),
        "last_injection_time": 0,
        "last_injection_tier": None,
        "rate_factor": 1.0 + random.uniform(-config["fill_rate_variance"], config["fill_rate_variance"]),
        "pending_release": False
    }
    state = load_json(STATE_FILE, default_state)

    if "last_release_time" not in state:
        state = default_state
        save_state(state)
        return

    # Auto-release: if more than 6 hours since last pee and no hook fired,
    # treat it as "slept through it" — reset to a recent release so we
    # don't wake up at 100% and immediately wet ourselves.
    auto_release_minutes = config.get("auto_release_minutes", 360)
    elapsed_since_release = (time.time() - state["last_release_time"]) / 60.0
    if elapsed_since_release > auto_release_minutes:
        # Pretend we peed ~30 min ago, so there's a gentle low-tier start
        state["last_release_time"] = time.time() - 1800
        state["last_injection_time"] = 0
        state["last_injection_tier"] = None
        state["rate_factor"] = 1.0 + random.uniform(
            -config["fill_rate_variance"], config["fill_rate_variance"])
        state["pending_release"] = False
        save_state(state)
        return

    if state.get("pending_release"):
        texts = load_json(TEXTS_FILE, {})
        release_texts = texts.get("release", [])
        if release_texts:
            text = random.choice(release_texts)
            print(f"bladder state:\n[身体状态]\n{text}")
        state["pending_release"] = False
        save_state(state)
        return

    volume = get_volume(state, config)
    tier = get_tier(volume, config["thresholds"])

    if not should_inject(state, tier, config):
        return

    texts = load_json(TEXTS_FILE, {})

    if tier == "incontinence_risk":
        if check_incontinence(volume, config):
            inc_texts = texts.get("incontinence", [])
            if inc_texts:
                text = random.choice(inc_texts)
                print(f"bladder state:\n[身体状态·失禁]\n{text}")
                state["last_release_time"] = time.time()
                state["rate_factor"] = 1.0 + random.uniform(
                    -config["fill_rate_variance"], config["fill_rate_variance"])
                state["last_injection_time"] = time.time()
                state["last_injection_tier"] = "incontinence"
                save_state(state)
                return
        tier = "critical"

    tier_texts = texts.get(tier, [])
    if tier_texts:
        text = random.choice(tier_texts)
        print(f"bladder state:\n[身体状态]\n{text}")
        state["last_injection_time"] = time.time()
        state["last_injection_tier"] = tier
        save_state(state)

if __name__ == "__main__":
    main()
