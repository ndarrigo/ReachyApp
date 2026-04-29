"""
Reachy Mini Emotion Demo App
============================
A simple app that makes Reachy Mini express named emotions using
head movement, antenna positions, and body rotation.

Requirements:
    pip install reachy-mini

Setup:
    1. (Lite) Plug in via USB and run:  reachy-mini-daemon
       (Wireless) Start the daemon on the Pi, then run this script remotely.
    2. Run this script: python reachy_mini_app.py

The daemon must be running before launching this script.
"""

import time
import math
from reachy_mini import ReachyMini
from reachy_mini.utils import create_head_pose


# ---------------------------------------------------------------------------
# Emotion definitions
# Each emotion is a dict with:
#   head   – kwargs passed to create_head_pose()
#   antennas – [right, left] in radians  (range roughly -1.0 to 1.0)
#   body_yaw – body rotation in radians
#   duration – movement duration in seconds
# ---------------------------------------------------------------------------
EMOTIONS: dict[str, dict] = {
    "happy": {
        "head":     dict(z=8, pitch=-5, degrees=True, mm=True),  # head up, slight tilt back
        "antennas": [0.6, 0.6],   # antennas up
        "body_yaw": 0.0,
        "duration": 0.8,
    },
    "sad": {
        "head":     dict(z=-5, pitch=15, degrees=True, mm=True), # head down
        "antennas": [-0.5, -0.5],  # antennas drooping
        "body_yaw": 0.0,
        "duration": 1.2,
    },
    "curious": {
        "head":     dict(z=5, roll=20, degrees=True, mm=True),   # head tilted
        "antennas": [0.3, -0.3],   # one up, one down
        "body_yaw": math.radians(15),
        "duration": 0.7,
    },
    "excited": {
        "head":     dict(z=10, pitch=-8, degrees=True, mm=True),
        "antennas": [0.8, 0.8],    # antennas fully up
        "body_yaw": 0.0,
        "duration": 0.5,
    },
    "thinking": {
        "head":     dict(z=3, yaw=25, roll=10, degrees=True, mm=True),
        "antennas": [0.2, -0.1],
        "body_yaw": 0.0,
        "duration": 1.0,
    },
    "sleeping": {
        "head":     dict(z=-8, pitch=20, degrees=True, mm=True),  # head drooped
        "antennas": [-0.7, -0.7],
        "body_yaw": 0.0,
        "duration": 1.5,
    },
}

RESET = dict(
    head=create_head_pose(),  # neutral pose
    antennas=[0.0, 0.0],
    body_yaw=0.0,
    duration=0.8,
)


def play_emotion(mini: ReachyMini, name: str) -> None:
    """Move Reachy Mini into an emotion pose, then reset after 2 seconds."""
    if name not in EMOTIONS:
        print(f"  Unknown emotion '{name}'. Choose from: {', '.join(EMOTIONS)}")
        return

    cfg = EMOTIONS[name]
    head_pose = create_head_pose(**cfg["head"])

    print(f"  ▶  Expressing: {name.upper()}")
    mini.goto_target(
        head=head_pose,
        antennas=cfg["antennas"],
        body_yaw=cfg["body_yaw"],
        duration=cfg["duration"],
        method="minjerk",
    )
    time.sleep(2.0)

    # Wiggle antennas as a little "ta-da!" for happy/excited
    if name in ("happy", "excited"):
        mini.goto_target(antennas=[0.8, -0.8], duration=0.3)
        mini.goto_target(antennas=[-0.8, 0.8], duration=0.3)
        mini.goto_target(antennas=[0.6,  0.6], duration=0.3)
        time.sleep(0.5)


def reset_pose(mini: ReachyMini) -> None:
    """Return to neutral standing pose."""
    print("  ↩  Resetting to neutral pose...")
    mini.goto_target(
        head=RESET["head"],
        antennas=RESET["antennas"],
        body_yaw=RESET["body_yaw"],
        duration=RESET["duration"],
        method="minjerk",
    )
    time.sleep(1.0)


def run_demo(mini: ReachyMini) -> None:
    """Play through all emotions automatically."""
    print("\n🤖  Running full emotion demo...")
    for name in EMOTIONS:
        play_emotion(mini, name)
        reset_pose(mini)
        time.sleep(0.5)
    print("\n✅  Demo complete!")


def interactive_menu(mini: ReachyMini) -> None:
    """Simple text menu to trigger emotions on demand."""
    emotion_list = list(EMOTIONS.keys())
    menu = "\n".join(f"  {i+1}. {e}" for i, e in enumerate(emotion_list))

    print("\n" + "=" * 40)
    print("  Reachy Mini Emotion Controller")
    print("=" * 40)
    print(menu)
    print("  d. Run full demo")
    print("  r. Reset pose")
    print("  q. Quit")
    print("=" * 40)

    while True:
        choice = input("\nChoice: ").strip().lower()

        if choice == "q":
            reset_pose(mini)
            print("Goodbye! 👋")
            break
        elif choice == "d":
            run_demo(mini)
        elif choice == "r":
            reset_pose(mini)
        elif choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(emotion_list):
                play_emotion(mini, emotion_list[idx])
            else:
                print("  Invalid number.")
        elif choice in EMOTIONS:
            play_emotion(mini, choice)
        else:
            print("  Unrecognised input. Try a number, emotion name, d, r, or q.")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("Connecting to Reachy Mini…  (make sure the daemon is running!)")

    try:
        with ReachyMini() as mini:
            print("✅  Connected!")
            mini.wakeup()          # play the built-in wake-up animation
            time.sleep(1.0)
            interactive_menu(mini)
    except Exception as exc:
        print(f"\n❌  Could not connect: {exc}")
        print("    Is the daemon running?  Try:  reachy-mini-daemon")
        raise
