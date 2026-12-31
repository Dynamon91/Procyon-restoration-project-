#!/bin/bash
set -e
export TEST_ROM="$PWD/test11/Test_11.private.gba"
H(){ python harness.py "$@"; }
B(){ python battle.py "$1" "$2";cp battle-final.state "$3"; }
python test11/replay_boss.py
B 41-volt.state m1 41-volt1.state
B 41-volt1.state m1 41-volt2.state
H in=41-volt2.state 100 out=41-volt2a.state
B 41-volt2a.state m1 41-volt3.state
# Voltock faints to the ace's Earth Power; choose Melazard normally.
H in=41-volt3.state 8:B 50 8:D 16 8:D 16 8:R 16 8:A 40 png=41-mel-menu.png out=41-mel-menu.state
H in=41-mel-menu.state 8:A 250 out=41-mel-ready0.state
python - <<'PY'
import harness as h,battle as b
h.load('41-mel-ready0.state');h.run(1);b.advance();print(b.menu(),b.battle());assert b.battle()[0]['sp']==34;h.state('41-mel-ready.state');h.screenshot('41-mel-ready.png')
PY
B 41-mel-ready.state m2 41-ace-win.state
H in=41-ace-win.state 100 out=41-last-ready.state
B 41-last-ready.state m2 41-win.state
H in=41-win.state 300 png=41-award.png out=41-award.state dump
python inspect.py
# exit and heal all, including fainted Voltock 
H in=41-award.state 8:A 250 8:A 250 8:B 180 224:D 180 png=41-exit.png out=41-exit.state dump
python route_elev.py 41-exit.state 3 6 34 22; cp route-result.state 41-pcappr.state
H in=41-pcappr.state 32:U 120 64:U 120 8:A 100 8:A 100 8:A 500 8:A 100 8:B 180 8:A 250 8:A 250 8:A 250 8:B 180 png=41-healed.png out=41-healed.state dump
H in=41-healed.state 8:START 100 8:R 16 8:D 16 8:A 100 png=41-seven-report.png out=41-seven-report.state
H in=41-seven-report.state 8:A 100 8:A 100 8:A 100 8:A 100 8:A 500 png=41-seven-saved.png out=41-seven-saved.state battery=41-seven-hashibami.sav
H importbattery=41-seven-hashibami.sav 180 8:START 120 8:A 120 8:A 120 8:START 120 8:A 120 8:A 140 png=41-seven-cold.png out=41-seven-cold.state dump
python inspect.py
