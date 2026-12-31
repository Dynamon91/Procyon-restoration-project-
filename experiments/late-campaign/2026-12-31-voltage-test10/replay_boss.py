import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import harness as h,battle as b
h.load('40-k1.state');h.run(100);b.cursor(1);h.press('A',100)
h.cmd('8:D,16,8:D,16,8:D,16,8:D,16,8:D,16,8:D,16,8:D,16,8:D,16,8:A,50,8:A,80,8:A,100'.split(','));b.advance()
print('heal',b.battle());h.run(80);b.cursor(2);h.press('A',100);h.press('D',16);h.press('D',16);h.press('R',16);h.press('A',40);h.press('A',250);b.advance()
print('switch',b.battle());h.state('40-volt.state')
