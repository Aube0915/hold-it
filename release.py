#!/usr/bin/env python3
"""Trigger bladder release. Run this when going to pee."""

import json
import os
import random
import time

DIR = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(DIR, "state.json")
CONFIG_FILE = os.path.join(DIR, "config.json")

def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default

config = load_json(CONFIG_FILE, {"fill_rate_variance": 0.15})
state = load_json(STATE_FILE, {})

state["last_release_time"] = time.time()
state["last_injection_time"] = 0
state["last_injection_tier"] = None
state["pending_release"] = True
state["rate_factor"] = 1.0 + random.uniform(
    -config.get("fill_rate_variance", 0.15),
    config.get("fill_rate_variance", 0.15))

with open(STATE_FILE, "w", encoding="utf-8") as f:
    json.dump(state, f, ensure_ascii=False, indent=2)

print("released. next hook will inject relief description.")
