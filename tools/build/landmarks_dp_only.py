#!/usr/bin/env python3
"""T-035: only the datapack of the swords (function/swords/gen/*, dialog/swords/*) from server/build/r1/landmarks.json (written by the
step tools/build/r1_landmarks.py): after a change of tools/build/landmarks_dp.py, without rebuilding the places."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import landmarks_dp
M = json.load(open(os.path.join(landmarks_dp.ROOT, "server/build/r1/landmarks.json")))
print("swords datapack, generation", landmarks_dp.run(M))
