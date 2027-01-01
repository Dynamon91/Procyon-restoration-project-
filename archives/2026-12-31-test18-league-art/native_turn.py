"""Normal controller attack; optional stop before next trainer opponent prompt."""
import harness as h,battle as b,sys
h.load(sys.argv[1]);h.run(90);b.advance();h.run(90)
if b.menu()=='fight':
 b.cursor(0);h.press('A',100)
 if b.menu()=='fight':h.press('A',100)
assert b.menu()=='moves',b.menu()
b.choose_move(int(sys.argv[2]));h.run(850)
if len(sys.argv)<4:b.advance()
h.state('battle-final.state');h.screenshot('battle-final.png');print(b.menu(),b.battle())
