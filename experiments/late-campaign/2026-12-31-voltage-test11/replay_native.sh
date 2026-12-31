#!/bin/bash
set -e
export TEST_ROM="$PWD/test11/Test_11.private.gba"
H(){ python harness.py "$@"; }
B(){ python battle.py "$1" "$2";cp battle-final.state "$3"; }
H importbattery=38-six-hashibami.sav 180 8:START 120 8:A 120 8:A 120 8:START 120 8:A 120 8:A 140 out=41-final-cold.state
H in=41-final-cold.state 32:D 100 out=41-final-city.state
python route_elev.py 41-final-city.state 3 6 29 35
cp route-result.state 41-final-gate.state
H in=41-final-gate.state 8:U 30 8:A 250 png=41-return.png 8:A 180 48:U 120 out=41-final-arena.state
H in=41-final-arena.state 128:U 120 8:A 250 png=41-stage-denied.png out=41-final-gd.state 8:A 150 80:L 48:D 100 8:A 250 png=41-west-denied.png 8:A 150 16:R 60 48:D 60 1:L 16 8:A 250 out=41-final-rhythm-start.state
H in=41-final-rhythm-start.state 8:A 250 8:A 120 png=41-rhythm-battle.png out=41-final-rhythm-battle.state
B 41-final-rhythm-battle.state m1 41-final-rhythm1.state; H in=41-final-rhythm1.state 80 out=41-final-rhythm1a.state
B 41-final-rhythm1a.state m1 41-final-rhythm2.state
H in=41-final-rhythm2.state 250 8:A 250 8:B 50 32:U 120 1:L 16 8:A 250 png=41-west-on.png out=41-final-west-on.state
H in=41-final-west-on.state 8:A 180 128:R 80 32:D 80 1:R 16 8:A 250 8:A 250 8:A 120 png=41-beat-battle.png out=41-final-beat-battle.state
B 41-final-beat-battle.state m0 41-final-beat1.state
H in=41-final-beat1.state 80 out=41-final-beat1a.state
B 41-final-beat1a.state m0 41-final-beat2.state
H in=41-final-beat2.state 250 8:A 250 8:B 50 32:U 120 1:R 16 8:A 250 png=41-east-on.png 8:A 250 png=41-stage-open-notice.png 8:A 250 out=41-final-stage-open.state
H in=41-final-stage-open.state 64:L 60 96:U 120 png=41-stage-leader.png out=41-final-leader.state 8:A 250 png=41-leader-intro.png 8:A 250 8:A 240 png=41-final-leader-battle.png out=41-final-leader-battle.state
B 41-final-leader-battle.state m1 41-k1.state
