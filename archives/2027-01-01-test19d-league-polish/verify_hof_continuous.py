"""One mGBA process from imported genuinely earned Champion battery through credits.
No state reload: libretro savestate doesn't retain battery across separate processes.
Read-only inspect, normal game inputs only.
"""
import sys
from pathlib import Path
import struct
from walk import *
source=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
importbattery(source)
run(180);run(8,'START');run(90);run(8,'A');run(250);run(8,'START');run(90);run(8,'A');run(250);run(8,'A');run(250)
assert pos()==(6,7,1,79),pos()
for _ in range(50):
 x,y,g,n=pos()
 if (x,y)==(6,3):break
 s=route(1,79,x,y,6,3,set());assert s,(x,y)
 run(16,s[0]);run(8)
else:raise AssertionError(pos())
assert pos()==(6,3,1,79)
screenshot(out/'continuous-champ-door.png')
run(8,'U');run(8);run(8,'A');run(180)
assert pos()[2:]==(1,80),pos()
screenshot(out/'continuous-hof-room.png')
for i in range(30):
 run(8,'A');run(250)
 b=C.string_at(lib.retro_get_memory_data(0),lib.retro_get_memory_size(0))
 if b[0x1cff8:0x1cffc]==bytes.fromhex('25200108'):
  screenshot(out/'continuous-hof-record.png');break
else:raise AssertionError('No Hall of Fame record')
for i in range(15):run(8,'A');run(250)
run(1200);screenshot(out/'continuous-credits-start.png')
run(6000);screenshot(out/'continuous-credits-mid.png')
run(12000);screenshot(out/'continuous-credits-end.png')
battery(out/'continuous-hof-finished.sav')
print('Recorded Hall of Fame and credits in one process.')
