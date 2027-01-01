import harness as h,battle as b,sys
h.load(sys.argv[1]);h.run(90);b.cursor(1);h.press('A',90);h.run(300,'D');h.run(8);h.press('U',16);h.press('U',16);h.press('A',60);h.press('A',100)
h.screenshot('test18/79-target-current.png')
h.press('A',250);h.press('A',180);h.press('A',180);h.press('B',90);b.advance();h.state('battle-final.state');h.screenshot('battle-final.png');print(b.menu(),b.battle())
