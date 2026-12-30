#!/bin/bash
# Bladder state hook — called by UserPromptSubmit
# Outputs state description to stdout for system-reminder injection
python3 "$(dirname "$0")/engine.py" 2>/dev/null
