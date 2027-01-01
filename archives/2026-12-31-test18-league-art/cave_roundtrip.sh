#!/bin/bash
set -e
python walk.py "$1" 13 0 12 15
python harness.py in=walk-result.state 32:D 300 out=test18/78-roku.state
python route_native.py test18/78-roku.state 3 9 6 30
python harness.py in=route-result.state 16:U 300 16:U 30 out=test18/78-cave.state
