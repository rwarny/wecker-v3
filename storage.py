import json
import os
from timer import Timer

def save_timers(timers, filename):
    timer_dicts = []
    for timer in timers:
        timer_dicts.append(timer.to_dict())

    with open (filename, 'w') as f:
        json.dump(timer_dicts, f, indent=4)

def load_timers(filename):
    if not os.path.exists(filename):
        return []
    
    try:
        with open(filename, 'r') as f:
            timer_dicts = json.load(f)
    
    except json.JSONDecodeError:
        return []
    
    timers = []
    for timer_dict in timer_dicts:
        timer = Timer.from_dict(timer_dict)
        timers.append(timer)
    
    return timers

def save_settings(settings, filename="settings.json"):
    with open(filename, 'w') as f:
        json.dump(settings, f, indent=4)

def load_settings(filename="settings.json"):
    if not os.path.exists(filename):
        return None
    
    try:
        with open(filename, 'r') as f:
            return json.load(f)
    except json.JSONDecodeError:
        return None