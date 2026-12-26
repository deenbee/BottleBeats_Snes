; ============================================================
;  Pestana GAME, entrada y salida de los juegos, y Bottle Shooter
;  gmode: 0 editor, 1 Bottle Shooter, 2 Bottle Racer
; ============================================================
REC    = $706600           ; records, detras de las canciones: "B3", botellas, carrera, arena
TOPC   = $20               ; prioridad del texto: por delante de los sprites
NB = 8
NS = 9
NP = 8

.ram
.org $1300
g_st:    .res 1            ; estado del juego
g_trg:   .res 2            ; sonidos desde el ultimo cuadro
g_wait:  .res 1
g_score: .res 2            ; puntaje / 10
g_best:  .res 2
g_new:   .res 1            ; record batido
g_shake: .res 1
g_cx:    .res 1            ; canon
g_cool:  .res 1
g_lives: .res 1
g_level: .res 1
g_next:  .res 2
g_combo: .res 1
g_tri:   .res 2
g_ice:   .res 2
g_n:     .res 1
g_tmp:   .res 2
b_k:     .res NB           ; tipo + 1, 0 libre
b_x:     .res NB
b_f:     .res NB
b_y:     .res NB
b_hp:    .res NB
b_hit:   .res NB
s_y:     .res NS           ; 0 libre
s_x:     .res NS
s_v:     .res NS
p_t:     .res NP
p_x:     .res NP
p_y:     .res NP
p_v:     .res NP
p_w:     .res NP

.code
; ------------------------------------------------------------
;  Menu
in_game:
  lda new
  and #J_U+J_D
  beq @nv
  inc dirty
  jsr updown
  lda #3
  sta v2
  lda cgame
  jsr wrap
  sta cgame
@nv:
  lda newl
  and #K_A
  bne @go
  rts
@go:
  jsr blank
  lda play
  bne @pl
  jsr play_go
@pl:
  jsr cls
  jsr oam_clear
  stz g_trg
  stz g_trg+1
  stz g_shake
  lda cgame
  cmp #2
  beq @arena
  cmp #1
  beq @race
  jsr shoot_init
  lda #1
  sta gmode
  rts
@race:
  jsr race_init
  lda #2
  sta gmode
  rts

@arena:
  jsr arena_init
  lda #3
  sta gmode
  rts

draw_game:
  stz t3
  ldy #t_game
  ldx #5*64+6
@g:                        ; titulo, dos renglones y record de cada juego
  phx
  lda #WHITE
  sta col
  jsr puts
  iny
  lda #GRAY
  sta col
  jsr @line
  jsr puts
  iny
  jsr @line
  jsr puts
  iny
  phy
  lda t3
  jsr rec_get
  lda #YELLOW
  sta col
  lda 4,s
  xba
  lda 3,s
  jsr @l3
  ldy #t_best
  jsr puts
  rep #$20
  lda g_best
  sta t2
  sep #$20
  jsr put16
  ply
  rep #$20
  pla
  clc
  adc #5*64
  tax
  sep #$20
  inc t3
  inc t3
  lda t3
  cmp #6
  bne @g
  lda #GRAY
  sta col
  ldx #21*64+6
  jsr puts
  iny
  ldx #22*64+6
  jmp puts
@line:                     ; X = principio del renglon siguiente
  rep #$20
  txa
  and #$FFC0
  clc
  adc #64+6
  tax
  sep #$20
  rts
@l3:
  rep #$20
  clc
  adc #3*64
  tax
  sep #$20
  rts

; ------------------------------------------------------------
;  Ciclo de los juegos: reemplaza al del editor mientras gmode no es 0
gloop:
  lda gmode                ; la arena lleva su propio ritmo de cuadros
  cmp #3
  beq @go
  lda #1
  sta ready
@w:
  jsr poll
  lda ready
  bne @w
@go:
  jsr pads
  lda pad
  and #J_SEL
  beq @ns
  jsr in_sel               ; tempo, kit y cambio de pestana funcionan igual
  lda tab
  cmp #6
  beq @up
  jmp game_off
@ns:
  stz seltap
  lda new
  and #J_ST
  beq @up
  jsr toggle
@up:
  jsr poll
  lda gmode
  cmp #1
  bne @r0
  jsr shoot
  bra @c
@r0:
  cmp #3
  bne @r
  jsr arena
  bra @c
@r:
  jsr race
@c:
  lda gmode
  bne gloop
game_off:
  jsr blank
  stz gmode
  jsr video_init
  jsr poll
  jsr sprites
  jsr draw
  jmp main

blank:                     ; apaga la pantalla al llegar el vblank
  lda $4212
  bpl blank
  lda #$80
  sta $2100
  stz $420C
  rts

cgram:                     ; A:X origen, Y bytes, al color ya puesto en $2121
  stx $4302
  sta $4304
  sty $4305
  stz $4300
  lda #$22
  sta $4301
  lda #1
  sta $420B
  rts

rec_get:                   ; A = 0 botellas, 2 carrera -> g_best
  rep #$30
  and #6
  tax
  lda f:REC
  cmp #$3342
  beq @ok
  lda #$3342
  sta f:REC
  lda #0
  sta f:REC+2
  sta f:REC+4
  sta f:REC+6
@ok:
  lda f:REC+2,x
  sta g_best
  sep #$20
  rts

rec_put:                   ; guarda el puntaje si es record; A igual que rec_get
  rep #$30
  and #6
  tax
  lda g_score
  cmp f:REC+2,x
  bcc @x
  beq @x
  sta f:REC+2,x
  sta g_best
  sep #$20
  lda #1
  sta g_new
@x:
  sep #$20
  rts

put16:                     ; t2 x 10, en 6 cifras
  phy
  ldy #0
@d:
  lda #$2F
  sta t1
  rep #$20
@s:
  inc t1
  lda t2
  sec
  sbc a:tens,y
  bcc @n
  sta t2
  bra @s
@n:
  sep #$20
  lda t1
  jsr putc
  iny
  iny
  cpy #10
  bne @d
  lda #'0'
  jsr putc
  ply
  rts

add_score:                 ; suma A (decenas)
  clc
  adc g_score
  sta g_score
  bcc @x
  inc g_score+1
@x:
  rts

fx:                        ; golpe de bateria: A = mascara
  sta a1
  sta a2
  lda #$13
  sta ac
  jmp apu

; ------------------------------------------------------------
;  Bottle Shooter
shoot_init:
  ldx #$4000
  stx $2116
  ldx #BAR_T_ADR
  ldy #BAR_T_LEN
  lda #BAR_T/65536
  jsr vram
  jsr poll
  ldx #$5000
  stx $2116
  ldx #BAR_M_ADR
  ldy #2048
  lda #BAR_M/65536
  jsr vram
  ldx #$6000
  stx $2116
  ldx #SH_T_ADR
  ldy #SH_T_LEN
  lda #SH_T/65536
  jsr vram
  jsr poll
  lda #80
  sta $2121
  ldx #BAR_P_ADR
  ldy #32
  lda #BAR_P/65536
  jsr cgram
  lda #128
  sta $2121
  ldx #SH_P_ADR
  ldy #256
  lda #SH_P/65536
  jsr cgram
  lda #$63                 ; sprites de 16 y 32 desde $6000
  sta $2101
  lda #$40
  sta $210B
  lda #$50
  sta $2108
  lda #$FF
  sta $2110
  sta $2110
  lda #$13
  sta $212C
  stz $2131
shoot_new:
  ldx #0
@z:
  stz b_k,x
  inx
  cpx #NB*6+NS*3+NP*5
  bne @z
  stz g_st
  stz g_score
  stz g_score+1
  stz g_new
  stz g_combo
  stz g_cool
  stz g_tri
  stz g_tri+1
  stz g_ice
  stz g_ice+1
  lda #112
  sta g_cx
  lda #3
  sta g_lives
  lda #1
  sta g_level
  ldx #40
  stx g_next
  lda #0
  jmp rec_get

shoot:
  lda g_shake
  beq @ns
  dec g_shake
@ns:
  lda g_st
  beq @run
  lda g_wait
  beq @ask
  dec g_wait
  jmp @draw
@ask:
  lda newl
  and #K_A
  beq @nb
  jsr shoot_new
  jmp @draw
@nb:
  lda new
  and #J_B
  beq @draw
  stz gmode
  rts
@run:
  jsr sh_cannon
  jsr sh_shots
  jsr sh_bottles
  jsr sh_spawn
@draw:
  jsr sh_sparks
  jsr poll
  jsr sh_draw
  jsr poll
  jmp sh_hud

sh_cannon:
  lda pad
  and #J_R
  beq @l
  lda g_cx
  clc
  adc #3
  cmp #221
  bcc @r
  lda #220
@r:
  sta g_cx
@l:
  lda pad
  and #J_L
  beq @f
  lda g_cx
  sec
  sbc #3
  cmp #5
  bcs @s
  lda #4
@s:
  sta g_cx
@f:
  ldx g_tri
  beq @nt
  dex
  stx g_tri
@nt:
  ldx g_ice
  beq @ni
  dex
  stx g_ice
@ni:
  lda g_cool
  beq @rdy
  dec g_cool
  rts
@rdy:
  lda newl
  and #K_A
  bne @fire
  lda padl                 ; A mantenida: dispara en cada corchea
  and #K_A
  beq @x
  lda play
  beq @x
  lda g_n                  ; paso nuevo?
  cmp vstep
  beq @x
  lda vstep
  sta g_n
  lsr a
  bcs @x
@fire:
  lda #8
  sta g_cool
  lda vstep
  sta g_n
  lda #0
  jsr @one
  ldx g_tri
  beq @x
  lda #1
  jsr @one
  lda #$FF
  jsr @one
@x:
  rts
@one:                      ; A = velocidad lateral
  ldx #NS-1
@o:
  ldy #0
  pha
  lda s_y,x
  beq @put
  pla
  dex
  bpl @o
  rts
@put:
  pla
  sta s_v,x
  lda g_cx
  clc
  adc #8
  sta s_x,x
  lda #176
  sta s_y,x
  rts

sh_shots:
  ldx #NS-1
@o:
  lda s_y,x
  beq @n
  sec
  sbc #6
  cmp #14
  bcs @k
  lda #0
@k:
  sta s_y,x
  lda s_x,x
  clc
  adc s_v,x
  clc
  adc s_v,x
  sta s_x,x
  cmp #242
  bcc @n
  stz s_y,x
@n:
  dex
  bpl @o
  rts

sh_bottles:
  ldx #NB-1
@b:
  lda b_k,x
  jeq @n
  lda b_hit,x
  beq @nh
  dec b_hit,x
@nh:
  ldy g_ice                ; hielo: se mueven uno de cada tres cuadros
  beq @mv
  lda frame
@m3:
  cmp #3
  bcc @m4
  sbc #3
  bra @m3
@m4:
  cmp #0
  bne @hits
@mv:
  lda b_k,x                ; velocidad por tipo y nivel
  dec a
  sta t0
  asl a
  asl a
  adc t0
  asl a
  adc g_level
  dec a
  asl a
  rep #$20
  and #$FF
  tay
  sep #$20
  lda b_f,x
  clc
  adc a:falls,y
  sta b_f,x
  lda b_y,x
  adc a:falls+1,y
  sta b_y,x
  cmp #188
  bcs @floor
  lda b_k,x                ; la pocion se balancea
  cmp #3
  bne @hits
  lda frame
  lsr a
  bcs @hits
  lda b_y,x
  and #$20
  beq @sl
  inc b_x,x
  bra @hits
@sl:
  dec b_x,x
@hits:
  ldy #NS-1
@s:
  lda a:s_y,y
  beq @sn
  clc
  adc #10
  sec
  sbc b_y,x                ; punta del corcho dentro de la botella
  bcc @sn
  cmp #34
  bcs @sn
  lda a:s_x,y
  sec
  sbc b_x,x
  bcs @p
  eor #$FF
  inc a
@p:
  cmp #11
  bcs @sn
  lda #0
  sta a:s_y,y
  jsr sh_hit
  lda b_k,x
  beq @n
@sn:
  dey
  bpl @s
@n:
  dex
  jpl @b
  rts
@floor:
  lda b_k,x
  stz b_k,x
  cmp #7                   ; dejar caer la bomba esta bien
  beq @n
  stz g_combo
  lda #2
  jsr sh_burst
  bra @n

sh_hit:                    ; la botella X recibe un corcho
  lda #4
  sta b_hit,x
  dec b_hp,x
  beq @dead
  phy
  lda #$40
  jsr fx
  ply
  rts
@dead:
  phy
  lda b_k,x
  pha
  cmp #7
  jeq @bomb
  lda #4
  jsr sh_burst
  lda #$50                 ; palma y percusion: vidrio roto
  jsr fx
  inc g_combo
  bne @nc
  dec g_combo
@nc:
  lda g_combo              ; multiplicador: 1 + racha / 5, hasta 8
  jsr sh_mult
  sta $4202
  pla
  pha
  rep #$20
  and #$FF
  tay
  sep #$20
  lda a:points-1,y
  sta $4203
  nop
  nop
  nop
  nop
  lda $4216
  jsr add_score
  pla
  cmp #3
  bne @ni
  ldy #300
  sty g_tri
@ni:
  cmp #4
  bne @np
  ldy #240
  sty g_ice
@np:
  stz b_k,x
  rep #$20
  lda g_score              ; nivel
  cmp g_next
  sep #$20
  bcc @x
  lda g_level
  cmp #10
  bcs @x
  inc g_level
  lda g_level
  sta $4202
  lda #40
  sta $4203
  nop
  nop
  rep #$20
  nop
  lda $4216
  clc
  adc g_next
  sta g_next
  sep #$20
@x:
  ply
  rts
@bomb:
  pla
  stz b_k,x
  stz g_combo
  lda #14
  sta g_shake
  lda #6
  jsr sh_burst
  lda #$81
  jsr fx
  dec g_lives
  bne @x
  lda #1
  sta g_st
  lda #40
  sta g_wait
  phx
  lda #0
  jsr rec_put
  plx
  ply
  rts

sh_mult:                   ; A = racha -> multiplicador
  ldy #0
@d:
  iny
  cpy #8
  beq @x
  sec
  sbc #5
  bcs @d
@x:
  tya
  rts

sh_burst:                  ; A astillas desde la botella X
  sta t3
  ldy #NP-1
@o:
  lda t3
  beq @x
  lda a:p_t,y
  bne @n
  dec t3
  lda #22
  sta a:p_t,y
  jsr random
  and #7
  clc
  adc b_x,x
  sta a:p_x,y
  jsr random
  and #15
  clc
  adc b_y,x
  sta a:p_y,y
  jsr random
  and #3
  sec
  sbc #2
  sta a:p_v,y
  jsr random
  and #1
  sec
  sbc #3
  sta a:p_w,y
@n:
  dey
  bpl @o
@x:
  rts

sh_sparks:
  ldx #NP-1
@o:
  lda p_t,x
  beq @n
  dec p_t,x
  lda p_x,x
  clc
  adc p_v,x
  sta p_x,x
  lda p_y,x
  clc
  adc p_w,x
  sta p_y,x
  lda p_t,x
  and #3
  bne @n
  inc p_w,x
@n:
  dex
  bpl @o
  rts

sh_spawn:                  ; los sonidos de la cancion traen botellas
  rep #$20
  lda g_trg
  stz g_trg
  sep #$20
  beq @x
  sta t2
  xba
  sta t2+1
  lda #4                   ; probabilidad (sonidos + 4) / 16
  sta t3
  ldy #16
@c:
  lsr t2+1
  ror t2
  bcc @c0
  inc t3
@c0:
  dey
  bne @c
  jsr random
  and #15
  cmp t3
  bcs @x
  lda g_level              ; hasta nivel / 2 + 4 a la vez
  lsr a
  clc
  adc #4
  cmp #NB
  bcc @mx
  lda #NB
@mx:
  rep #$20
  and #$FF
  tax
  sep #$20
  dex
@f:
  lda b_k,x
  beq @put
  dex
  bpl @f
@x:
  rts
@put:
  jsr random
  jsr random
  and #127
  ldy #0
@k:
  iny
  cmp a:kinds-1,y
  bcs @k
  tya
  sta b_k,x
  lda #1
  cpy #5
  bne @hp
  lda #3
@hp:
  sta b_hp,x
  jsr random
  jsr random
  sta $4202
  lda #208
  sta $4203
  stz b_f,x
  stz b_hit,x
  lda $4217
  clc
  adc #16
  sta b_x,x
  lda #2
  sta b_y,x
  rts

sh_draw:
  jsr oam_clear
  ldx #0
  stx oamx
  lda #2                   ; el canon mide 32 x 32
  sta OAMHI
  lda g_cx
  sta t0
  lda #184
  sta t0+1
  lda vstep                ; salta con cada negra
  and #3
  bne @c
  lda play
  beq @c
  dec t0+1
  dec t0+1
@c:
  stz t1
  lda #$20
  sta t1+1
  lda g_st
  bne @nc
  jsr spr
  bra @cd
@nc:
  lda #$E0
  sta t0+1
  jsr spr
@cd:
  ldy #0
@s:
  lda a:s_y,y
  beq @sn
  sta t0+1
  lda a:s_x,y
  sta t0
  lda #64
  sta t1
  lda #$2A
  sta t1+1
  jsr spr
@sn:
  iny
  cpy #NS
  bne @s
  ldy #0
@p:
  lda a:p_t,y
  beq @pn
  lda a:p_x,y
  sta t0
  lda a:p_y,y
  sta t0+1
  ldx #$2242               ; astilla (paleta 1)
  tya
  lsr a
  bcs @pc
  ldx #$2C44               ; destello (paleta 6)
@pc:
  stx t1
  jsr spr
@pn:
  iny
  cpy #NP
  bne @p
  ldy #0
@b:
  lda a:b_k,y
  beq @bn
  pha
  lda a:b_hit,y            ; parpadea al recibir un golpe
  and #1
  beq @v
  pla
  bra @bn
@v:
  lda a:b_x,y
  sta t0
  lda a:b_y,y
  sta t0+1
  pla
  pha
  asl a
  ora #$20
  sta t1+1
  pla
  cmp #7
  bne @nb
  lda #78
  bra @t
@nb:
  asl a
  clc
  adc #2
@t:
  sta t1
  jsr spr
  lda t0+1
  clc
  adc #16
  sta t0+1
  lda t1
  clc
  adc #32
  sta t1
  jsr spr
@bn:
  iny
  cpy #NB
  bne @b
  rts

sh_hud:
  lda #GRAY+TOPC
  sta col
  ldx #1*64+2
  ldy #t_score
  jsr puts
  lda #WHITE+TOPC
  sta col
  rep #$20
  lda g_score
  sta t2
  sep #$20
  jsr put16
  inx
  inx
  inx
  inx
  lda #GRAY+TOPC
  sta col
  ldy #t_best
  jsr puts
  lda #YELLOW+TOPC
  sta col
  rep #$20
  lda g_best
  sta t2
  sep #$20
  jsr put16
  ldx #2*64+2
  lda #GRAY+TOPC
  sta col
  ldy #t_lives
  jsr puts
  lda #RED+TOPC
  sta col
  lda g_lives
  ora #$30
  jsr putc
  lda #GRAY+TOPC
  sta col
  ldy #t_level
  jsr puts
  lda #GREEN+TOPC
  sta col
  lda g_level
  jsr put2
  lda #GRAY+TOPC
  sta col
  ldy #t_combo
  jsr puts
  lda #YELLOW+TOPC
  sta col
  lda g_combo
  phx
  jsr sh_mult
  plx
  ora #$30
  jsr putc
  ; --- mensajes
  lda #WHITE+TOPC
  sta col
  ldy #t_blank
  lda g_st
  beq @run
  lda #RED+TOPC
  sta col
  ldy #t_over
  ldx #11*64+18
  jsr puts
  lda #YELLOW+TOPC
  sta col
  ldy #t_again2
  lda g_new
  beq @m
  ldy #t_newrec
  bra @m
@run:
  ldx #11*64+18
  jsr puts
  ldy #t_blank
  lda play
  bne @m
  ldy #t_pstart
@m:
  ldx #13*64+4
  jmp puts

; ------------------------------------------------------------
tens:    .word 10000, 1000, 100, 10, 1
points:  .byte 1,2,3,2,5,10,0
kinds:   .byte 58,78,88,97,105,109,128
t_game:  .byte "BOTTLE SHOOTER",0,"BOTTLES FALL TO YOUR BEAT",0,"PAD: MOVE   A: FIRE",0
         .byte "BOTTLE RACER",0,"DODGE BOTTLES AND RIVALS",0,"PAD: STEER A: GAS B: BRAKE",0
         .byte "BOTTLE ARENA",0,"SPEAKERS BRING ENEMIES",0,"PAD: WALK A: FIRE LR: SIDE",0
         .byte "START: MUSIC ON OR OFF",0,"SELECT+LR PAD: LEAVE",0
t_hgame: .byte "UP DOWN: CHOOSE  A: PLAY",0
t_score: .byte "SCORE ",0
t_best:  .byte "BEST ",0
t_lives: .byte "LIVES ",0
t_level: .byte "  LEVEL ",0
t_combo: .byte "  COMBO X",0
t_over:  .byte "  GAME OVER  ",0
t_blank: .byte "                          ",0
t_again2: .byte "   A: AGAIN    B: MENU    ",0
t_newrec: .byte "NEW RECORD! A:AGAIN B:MENU",0
t_pstart: .byte "  START: PLAY THE SONG    ",0
.include "race.s"
.include "arena.s"
