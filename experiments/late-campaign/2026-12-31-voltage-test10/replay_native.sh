#!/bin/bash
set -e
export TEST_ROM="$PWD/test10/Test_10.private.gba"
H(){ python harness.py "$@"; }
B(){ python battle.py "$1" "$2";cp battle-final.state "$3"; }
H importbattery=38-six-hashibami.sav 180 8:START 120 8:A 120 8:A 120 8:START 120 8:A 120 8:A 140 out=40-final-cold.state
H in=40-final-cold.state 32:D 100 out=40-final-city.state
python route_elev.py 40-final-city.state 3 6 29 35
cp route-result.state 40-final-gate.state
H in=40-final-gate.state 8:U 30 8:A 250 png=40-return.png 8:A 180 48:U 120 out=40-final-arena.state
H in=40-final-arena.state 128:U 120 8:A 250 png=40-stage-denied.png out=40-final-gd.state 8:A 150 80:L 48:D 100 8:A 250 png=40-west-denied.png 8:A 150 16:R 60 48:D 60 1:L 16 8:A 250 out=40-final-rhythm-start.state
H in=40-final-rhythm-start.state 8:A 250 8:A 120 png=40-rhythm-battle.png out=40-final-rhythm-battle.state
B 40-final-rhythm-battle.state m1 40-final-rhythm1.state; H in=40-final-rhythm1.state 80 out=40-final-rhythm1a.state
B 40-final-rhythm1a.state m1 40-final-rhythm2.state
H in=40-final-rhythm2.state 250 8:A 250 8:B 50 32:U 120 1:L 16 8:A 250 png=40-west-on.png out=40-final-west-on.state
H in=40-final-west-on.state 8:A 180 128:R 80 32:D 80 1:R 16 8:A 250 8:A 250 8:A 120 png=40-beat-battle.png out=40-final-beat-battle.state
B 40-final-beat-battle.state m0 40-final-beat1.state
H in=40-final-beat1.state 80 out=40-final-beat1a.state
B 40-final-beat1a.state m0 40-final-beat2.state
H in=40-final-beat2.state 250 8:A 250 8:B 50 32:U 120 1:R 16 8:A 250 png=40-east-on.png 8:A 250 png=40-stage-open-notice.png 8:A 250 out=40-final-stage-open.state
H in=40-final-stage-open.state 64:L 60 96:U 120 png=40-stage-leader.png out=40-final-leader.state 8:A 250 png=40-leader-intro.png 8:A 250 8:A 240 png=40-final-leader-battle.png out=40-final-leader-battle.state
B 40-final-leader-battle.state m1 40-k1.state
