#!/bin/bash
set -e
python route_native.py "$1" 1 39 7 16
python harness.py in=route-result.state 32:D 300 out=test18/78-ret.state
python route_native.py test18/78-ret.state 3 9 11 7
python harness.py in=route-result.state 16:U 300 out=test18/78-lobby.state
python walk.py test18/78-lobby.state 13 0 5 10
python harness.py in=walk-result.state 8:U 8 8:A 90 8:A 90 8:A 250 8:A 250 8:A 90 8:A 250 8:A 120 8:B 90 8:A 250 8:B 90 png=test18/78-healed.png out=test18/78-healed.state dump
python inspect.py
