push {r4,r5,lr}
adds r4,r0,#0
ldr r1, =0x02022aac
ldr r1,[r1]
movs r2,#8
tst r1,r2
bne normal
ldr r1,=0x03005048
ldr r1,[r1]
ldrh r1,[r1,#4]
ldr r2,=0x3b01
cmp r1,r2
bne normal
ldr r1,=0x02023b9c
ldrh r1,[r1]
cmp r1,#210
bne normal
adds r0,r4,#0
movs r1,#2
ldr r2,=0x8ef10e8
ldr r3,=0x0810acf5
ldr r5,=0x08109969
bl via
pop {r4,r5}
pop {r0}
bx r0
normal:
adds r0,r4,#0
pop {r4,r5}
pop {r3}
mov lr,r3
ldr r3,=0x080a30dd
bx r3
via:
bx r5
.align 2
