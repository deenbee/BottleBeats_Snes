; ============================================================
;  Bottle Racer: Modo 7 con camara que gira detras del auto
;  Posiciones en 1/64 de pixel de mapa: el mapa de 1024 da la vuelta solo en 16 bits.
;  Rumbos de 512 por vuelta; 0 mira hacia arriba y crece hacia la derecha.
; ============================================================
NOBJ  = 14                 ; 0-7 arboles, 8-11 botellas, 12-13 rivales
TX    = $7E2000            ; recorrido: 256 puntos (x, y, rumbo) y 32 arboles
TY    = $7E2200
TH    = $7E2400
TT    = $7E2600
RK_BOT = 1
RK_GOLD = 2
RK_TREE = 3
RK_SPK = 4
FARZ  = 15360              ; 480 x 32
CARZ  = 2560               ; 80 x 32

.ram
.org $1400
r_px:    .res 2
r_py:    .res 2
r_hd:    .res 2            ; rumbo x 128
r_tr:    .res 2            ; giro
r_sp:    .res 2            ; velocidad 8.8, 63 = maxima
r_h:     .res 2            ; rumbo 0-511
r_cx:    .res 2            ; camara
r_cy:    .res 2
r_pt:    .res 2            ; punto del recorrido x 2
r_lat:   .res 2
r_fwd:   .res 2
r_cos:   .res 2
r_dx:    .res 2
r_dy:    .res 2
r_i:     .res 2
r_j:     .res 2
r_stage: .res 2
r_time:  .res 1
r_tick:  .res 1
r_cd:    .res 1
r_inv:   .res 1
r_boom:  .res 1
r_turbo: .res 1
r_gap:   .res 1
r_rgap:  .res 1
r_lost:  .res 1
r_wrong: .res 1
r_brk:   .res 1
r_beat:  .res 1
r_msg:   .res 2
r_mt:    .res 1
r_next:  .res 1            ; hay que cargar otro circuito
r_ord:   .res NOBJ+2       ; de cerca a lejos (indices x 2)
o_k:     .res NOBJ*2+2     ; el 14 es el auto propio, solo para ordenar
o_x:     .res NOBJ*2+2
o_y:     .res NOBJ*2+2
o_z:     .res NOBJ*2+2     ; 1/32 de pixel
o_r:     .res NOBJ*2+2
o_done:  .res NOBJ*2+2
o_s:     .res NOBJ*2+2     ; rivales: posicion en el recorrido, 8.8 puntos
o_l:     .res NOBJ*2+2     ; carril
o_v:     .res NOBJ*2+2
; tablas HDMA y sus copias pendientes
h_a:     .res 10
h_b:     .res 10
h_c:     .res 10
h_v:     .res 10
h_h:     .res 7
n_a:     .res 4
n_b:     .res 4
n_c:     .res 4
n_v:     .res 2
n_x:     .res 2
n_y:     .res 2
n_h:     .res 2
n_sky:   .res 2

.code
; ------------------------------------------------------------
;  A (con signo) x seno del rumbo X -> A. Todo en 16 bits.
mulcos:
.a16
  pha
  txa
  clc
  adc #128
  and #511
  tax
  pla
mulsin:
  sta mb
  bpl @p
  eor #$FFFF
  inc a
@p:
  sta ma
  txa
  and #$0100
  beq @s
  lda mb
  eor #$8000
  sta mb
@s:
  txa
  and #$00FF
  tax
  sep #$20
  lda a:sint,x
  sta $4202
  bra mulgo
.a16
mulfrac:                   ; A (con signo) x fraccion t3 (byte)
  sta mb
  bpl @p
  eor #$FFFF
  inc a
@p:
  sta ma
  sep #$20
  lda t3
  sta $4202
mulgo:
  lda ma
  sta $4203
  rep #$20
  nop
  nop
  lda $4216
  xba
  and #$00FF
  sta mr
  sep #$20
  lda ma+1
  sta $4203
  rep #$20
  nop
  nop
  lda $4216
  clc
  adc mr
  bit mb
  bpl @x
  eor #$FFFF
  inc a
@x:
  rts
.a8

; ------------------------------------------------------------
race_init:
  lda #$63
  sta $2101
  lda #$45                 ; textos en $5000, cielo en $4000
  sta $210B
  lda #$58
  sta $2107
  lda #$4C
  sta $2108
  lda #$13
  sta $212C
  stz $2131
  stz $211A
  lda #$FF
  sta $2110
  sta $2110
  ldx #$5000
  stx $2116
  ldx #GFX_BG_ADR
  ldy #3072
  lda #GFX_BG/65536
  jsr vram
  stz $2116
  stz $2117
  ldx #M7_T_ADR            ; tiles del Modo 7: bytes altos
  stx $4302
  lda #M7_T/65536
  sta $4304
  ldx #16384
  stx $4305
  stz $4300
  lda #$19
  sta $4301
  lda #1
  sta $420B
  jsr poll
  ldx #$6000
  stx $2116
  ldx #RC_T_ADR
  ldy #RC_T_LEN
  lda #RC_T/65536
  jsr vram
  jsr poll
  lda #128
  sta $2121
  ldx #RC_P_ADR
  ldy #256
  lda #RC_P/65536
  jsr cgram
  ; --- canales HDMA: 1 modo de video, 2 M7HOFS, 3 a 6 matriz, 7 M7VOFS
  stz $4310
  lda #$05
  sta $4311
  ldx #m7mode
  stx $4312
  stz $4314
  lda #$02
  sta $4320
  lda #$0D
  sta $4321
  ldx #h_h
  stx $4322
  stz $4324
  ldx #$1B42
  stx $4330
  ldx #$1C42
  stx $4340
  ldx #$1D42
  stx $4350
  ldx #$1E42
  stx $4360
  ldx #$0E42
  stx $4370
  ldx #h_a
  stx $4332
  stx $4362
  ldx #h_b
  stx $4342
  ldx #h_c
  stx $4352
  ldx #h_v
  stx $4372
  stz $4334
  stz $4344
  stz $4354
  stz $4364
  stz $4374
  stz $4377
  ldx #0
@h:
  lda #85                  ; 85 lineas de cielo, 127 y 13 de ruta
  sta h_a,x
  sta h_b,x
  sta h_c,x
  sta h_v,x
  lda #$FF
  sta h_a+3,x
  sta h_b+3,x
  sta h_c+3,x
  sta h_v+3,x
  lda #$8D
  sta h_a+6,x
  sta h_b+6,x
  sta h_c+6,x
  sta h_v+6,x
  stz h_a+9
  stz h_b+9
  stz h_c+9
  stz h_v+9
  ldx #m7top
  stx h_v+1
  lda #85
  sta h_h
  stz h_h+1
  stz h_h+2
  lda #1
  sta h_h+3
  stz h_h+6

race_new:
  ldx #r_px
@z:
  stz $0000,x
  inx
  cpx #h_a
  bne @z
  ldx #0                   ; orden inicial, con el auto propio
@o:
  txa
  asl a
  sta r_ord,x
  inx
  cpx #NOBJ+1
  bne @o
  stz g_st
  stz g_score
  stz g_score+1
  stz g_new
  ldx #1
  stx r_stage
  lda #40
  sta r_time
  lda #180
  sta r_cd
  lda #2
  jsr rec_get

race_load:                 ; circuito y paisaje de la etapa; el auto va a la salida
  lda r_stage
@m:
  cmp #4
  bcc @t
  sbc #3
  bra @m
@t:
  dec a
  sta t0
  asl a
  adc t0
  asl a
  asl a
  adc t0                   ; x 13 bytes por circuito
  rep #$20
  and #$FF
  tax
  sep #$20
  lda a:tracks,x           ; mapa: bytes bajos de la VRAM
  sta mp
  lda a:tracks+1,x
  sta mp+1
  lda a:tracks+2,x
  sta mp+2
  phx
  stz $2115
  stz $2116
  stz $2117
  ldy mp
  sty $4302
  lda mp+2
  sta $4304
  ldy #16384
  sty $4305
  stz $4300
  lda #$18
  sta $4301
  lda #1
  sta $420B
  lda #$80
  sta $2115
  jsr poll
  plx
  phx
  ldy a:tracks+3,x         ; recorrido, a la RAM alta
  sty $4302
  lda a:tracks+5,x
  sta $4304
  ldy #1568
  sty $4305
  ldy #$2000
  sty $2181
  stz $2183
  stz $4300
  lda #$80
  sta $4301
  lda #1
  sta $420B
  ldy #$4000               ; cielo: tiles, mapa y dos paletas seguidos
  sty $2116
  lda a:tracks+8,x
  pha
  ldy a:tracks+9,x
  phy
  ldy a:tracks+6,x
  tyx
  ply
  pla
  jsr vram
  ldy #$4C00
  sty $2116
  ldy #2048
  sty $4305
  lda #1
  sta $420B
  lda #80
  sta $2121
  lda #1
  jsr @pal
  lda #112
  sta $2121
  lda #1
  jsr @pal
  plx
  jsr poll
  rep #$20
  stz r_pt
  stz r_tr
  lda f:TX
  sta r_px
  lda f:TY
  sta r_py
  lda f:TH
  xba
  lsr a                    ; rumbo x 128
  sta r_hd
  ldx #26
  lda #0
@k:
  sta o_k,x
  dex
  dex
  bpl @k
  sep #$20
  stz r_boom
  lda #10
  sta r_gap
  lda #6
  sta r_rgap
  stz r_j                  ; los seis arboles que vienen
  stz r_j+1
@tr:
  jsr add_tree
  inc r_j
  lda r_j
  cmp #6
  bne @tr
  jsr race_cam
  jmp race_copy
@pal:                      ; la DMA sigue donde quedo
  sta t0
  stz $4300
  lda #$22
  sta $4301
  ldy #32
  sty $4305
  lda #1
  sta $420B
  rts

; arbol r_j (0-31) a su lugar
add_tree:
  lda r_j
  and #31
  rep #$20
  and #$FF
  tax
  asl a
  asl a
  asl a
  asl a
  tay                      ; punto x 2
  lda f:TT,x
  and #$FF
  cmp #$80
  bcc @p
  ora #$FF00
@p:
  pha
  lda r_j
  and #7
  asl a
  sta r_i
  pla
  bne @go
  ldx r_i
  stz o_k,x
  sep #$20
  rts
.a16
@go:
  jsr lane_pos
  ldx r_i
  lda r_dx
  sta o_x,x
  lda r_dy
  sta o_y,x
  lda #RK_TREE
  sta o_k,x
  sep #$20
  rts

; r_dx, r_dy = punto Y (x 2) corrido A pixeles hacia la derecha
lane_pos:
.a16
  xba                      ; x 64
  and #$FF00
  lsr a
  lsr a
  cmp #$2000               ; conserva el signo
  bcc @p
  ora #$C000
@p:
  sta r_cos
  tyx
  lda f:TH,x
  phy
  tax
  phx
  lda r_cos
  jsr mulcos
  sta r_dx
  plx
  lda r_cos
  jsr mulsin
  sta r_dy
  plx
  lda f:TX,x
  clc
  adc r_dx
  sta r_dx
  lda f:TY,x
  clc
  adc r_dy
  sta r_dy
  rts
.a8

; ------------------------------------------------------------
race:
  lda r_next
  beq @nl
  stz r_next
  jsr blank
  jsr race_load
  jsr race_draw
  jmp race_hud
@nl:
  lda g_st
  beq @count
  cmp #1
  beq @go
  lda g_wait               ; termino
  beq @ask
  dec g_wait
  bra @go
@ask:
  lda newl
  and #K_A
  beq @nb
  jsr blank
  jsr race_new
  jsr race_draw
  jmp race_hud
@nb:
  lda new
  and #J_B
  beq @go
  stz gmode
  rts
@count:
  dec r_cd
  lda r_cd
  beq @start
  cmp #179
  beq @beep
  cmp #120
  beq @beep
  cmp #60
  bne @go
@beep:
  lda #$40
  jsr fx
  bra @go
@start:
  inc g_st
  lda #$10
  jsr fx
  ldx #t_go
  jsr race_say
@go:
  jsr race_drive
  jsr poll
  jsr race_cam
  jsr race_track
  jsr poll
  jsr race_objs
  jsr poll
  lda g_st
  cmp #1
  bne @ns
  jsr race_clock
  jsr race_spawn
@ns:
  stz g_trg
  stz g_trg+1
  jsr race_draw
  jsr poll
  jmp race_hud

race_say:                  ; mensaje X
  stx r_msg
  lda #75
  sta r_mt
  rts

race_clock:
  inc r_tick
  lda r_tick
  cmp #60
  bcc @x
  stz r_tick
  dec r_time
  bne @x
  lda #2                   ; fin
  sta g_st
  lda #60
  sta g_wait
  lda #2
  jsr rec_put
  lda #$81
  jmp fx
@x:
  rts

; ------------------------------------------------------------
;  Manejo
race_drive:
  stz r_brk
  lda r_inv
  beq @ni
  dec r_inv
@ni:
  lda r_boom
  beq @nb
  dec r_boom
@nb:
  lda g_st
  beq @still
  cmp #2
  beq @coast
  lda pad
  and #J_B
  bne @brake
  lda r_turbo
  bne @turbo
  lda padl
  and #K_A
  beq @coast
  rep #$20
  lda r_sp
  clc
  adc #64
  cmp #63*256
  bcc @set
  sec                      ; tras el turbo baja de a poco
  sbc #64+48
  cmp #63*256
  bcs @set
  lda #63*256
  bra @set
.a8
@still:
  rts
@turbo:
  dec r_turbo
  rep #$20
  lda r_sp
  clc
  adc #220
  cmp #80*256
  bcc @set
  lda #80*256
  bra @set
.a8
@brake:
  inc r_brk
  rep #$20
  lda r_sp
  sec
  sbc #240
  bra @neg
.a8
@coast:
  rep #$20
  lda r_sp
  sec
  sbc #44
@neg:
  bcs @set
  lda #0
@set:
  sta r_sp
  ; --- pasto: la ruta se lee del mismo mapa que se dibuja
  lda r_px
  xba
  lsr a
  and #127
  sta t0
  lda r_py
  and #$FE00
  lsr a
  lsr a
  ora t0
  tay
  lda [mp],y
  and #$FF
  tax
  sep #$20
  lda a:roadt,x
  bne @road
  rep #$20
  lda r_sp
  cmp #20*256
  bcc @road2
  sbc #360
  sta r_sp
@road2:
  sep #$20
@road:
  ; --- volante
  rep #$20
  lda g_st
  and #$FF
  cmp #1
  bne @cen
  lda r_sp
  cmp #3*256
  bcc @cen
  lda pad
  and #J_L
  beq @nl
  lda r_tr
  sec
  sbc #44
  bpl @tl
  cmp #65536-400
  bcs @tset
  lda #65536-400
@tl:
  bra @tset
@nl:
  lda pad
  and #J_R
  beq @cen
  lda r_tr
  clc
  adc #44
  bmi @tset
  cmp #400
  bcc @tset
  lda #400
  bra @tset
@cen:
  lda r_tr                 ; vuelve al centro
  bmi @cn
  sec
  sbc #70
  bcs @tset
  lda #0
  bra @tset
@cn:
  clc
  adc #70
  bmi @tset
  lda #0
@tset:
  sta r_tr
  clc
  adc r_hd
  sta r_hd
  ; --- avance: velocidad x 3 / 256, en 1/64 de pixel
  lda r_sp
  asl a
  adc r_sp
  xba
  and #$FF
  sta r_fwd
  jsr head_h
  lda r_fwd
  ldx r_h
  jsr mulsin
  clc
  adc r_px
  sta r_px
  lda r_fwd
  ldx r_h
  jsr mulcos
  sta r_fwd
  lda r_py
  sec
  sbc r_fwd
  sta r_py
  sep #$20
  rts

head_h:
.a16
  lda r_hd
  xba
  and #$FF
  asl a
  sta r_h
  lda r_hd
  and #$80
  beq @x
  inc r_h
@x:
  rts
.a8

; camara a 80 pixeles detras del auto, y lo que necesita la HDMA
race_cam:
  rep #$20
  jsr head_h
  lda #80*64
  ldx r_h
  jsr mulsin
  sta t0
  lda r_px
  sec
  sbc t0
  sta r_cx
  lda #80*64
  ldx r_h
  jsr mulcos
  clc
  adc r_py
  sta r_cy
  lda r_cx
  jsr @px
  sta n_x
  sec
  sbc #128
  sta n_h
  lda r_cy
  jsr @px
  sta n_y
  lda #1023                ; rampa de M7VOFS
  sec
  sbc n_y
  asl a
  clc
  adc #vramp
  sta n_v
  lda r_h                  ; cielo: 9 vueltas del dibujo por giro completo
  lsr a
  lsr a
  sta n_sky
  lda r_h
  asl a
  adc n_sky
  sta n_sky
  lda r_h
  ldy #0
  jsr @ptr
  lda r_h
  clc
  adc #128
  ldy #4
  jsr @ptr
  lda r_h
  sec
  sbc #128
  ldy #8
  jsr @ptr
  sep #$20
  rts
.a16
@px:
  lsr a
  lsr a
  lsr a
  lsr a
  lsr a
  lsr a
  rts
@ptr:
  and #511
  sta t0
  asl a
  adc t0
  tax
  lda a:mtab,x
  sta a:n_a,y
  lda a:mtab+1,x
  xba
  and #$FF
  sta a:n_a+2,y
  rts
.a8

race_nmi:
  ldx #$5800
  stx $2116
  ldx #MAP
  ldy #704
  lda #0
  jsr vram
race_copy:
  lda n_x
  sta $211F
  lda n_x+1
  sta $211F
  lda n_y
  sta $2120
  lda n_y+1
  sta $2120
  lda n_sky
  sta $210F
  lda n_sky+1
  sta $210F
  lda n_a+2
  sta $4337
  sta $4367
  lda n_b+2
  sta $4347
  lda n_c+2
  sta $4357
  rep #$20
  lda n_h
  sta h_h+4
  lda n_a
  sta h_a+1
  sta h_a+4
  clc
  adc #254
  sta h_a+7
  lda n_b
  sta h_b+1
  sta h_b+4
  clc
  adc #254
  sta h_b+7
  lda n_c
  sta h_c+1
  sta h_c+4
  clc
  adc #254
  sta h_c+7
  lda n_v
  sta h_v+4
  clc
  adc #254
  sta h_v+7
  sep #$20
  lda #$FE
  sta $420C
  rts

; ------------------------------------------------------------
;  Avance por el recorrido: compara con el punto siguiente
race_track:
  lda g_st
  cmp #1
  beq @go
  rts
@go:
  rep #$20
  lda r_pt
  clc
  adc #2
  and #511
  tax
  lda r_px
  sec
  sbc f:TX,x
  cmp #$8000
  ror a
  sta r_dx
  lda r_py
  sec
  sbc f:TY,x
  cmp #$8000
  ror a
  sta r_dy
  lda f:TH,x
  sta r_i
  tax
  lda r_dx
  jsr mulsin
  sta r_fwd
  ldx r_i
  lda r_dy
  jsr mulcos
  sta t0
  lda r_fwd
  sec
  sbc t0
  sta r_fwd
  ldx r_i
  lda r_dx
  jsr mulcos
  sta r_lat
  ldx r_i
  lda r_dy
  jsr mulsin
  clc
  adc r_lat
  bpl @ab
  eor #$FFFF
  inc a
@ab:
  sta r_lat
  lda r_h                  ; contramano: mas de 135 grados de diferencia
  sec
  sbc r_i
  clc
  adc #192
  and #511
  cmp #385
  sep #$20
  lda #0
  rol a
  sta r_wrong
  rep #$20
  lda r_lat
  cmp #110*32
  sep #$20
  bcs @lost
  stz r_lost
  lda r_fwd+1
  bpl @adv
  rts
@lost:
  inc r_lost               ; demasiado lejos: vuelve a la ruta
  lda r_lost
  cmp #100
  bcc @r
  stz r_lost
  rep #$20
  ldx r_pt
  lda f:TX,x
  sta r_px
  lda f:TY,x
  sta r_py
  lda f:TH,x
  xba
  lsr a
  sta r_hd
  stz r_sp
  stz r_tr
  sep #$20
  lda #90
  sta r_inv
@r:
  rts
@adv:
  rep #$20
  lda r_pt
  clc
  adc #2
  and #511
  sta r_pt
  sep #$20
  bne @same
  lda r_pt+1
  bne @same
  ; --- meta: tiempo extra y otro circuito
  inc r_stage
  bne @st
  dec r_stage
@st:
  ldy #7
  lda r_stage
  cmp #7
  bcs @b
  rep #$20
  and #$FF
  tay
  sep #$20
@b:
  lda a:r_bonus-2,y
  clc
  adc r_time
  cmp #99
  bcc @t
  lda #99
@t:
  sta r_time
  inc r_next
  lda #$90
  jsr fx
  ldx #t_check
  jsr race_say
  lda #50
  jmp add_score
@same:
  lda r_gap
  beq @ng
  dec r_gap
@ng:
  lda r_rgap
  beq @nr
  dec r_rgap
@nr:
  lda r_pt
  and #15
  bne @nt
  rep #$20                 ; cada 8 puntos aparece un arbol mas adelante
  lda r_pt
  lsr a
  lsr a
  lsr a
  lsr a
  clc
  adc #5
  and #31
  sta r_j
  sep #$20
  jsr add_tree
  lda #1
  jmp add_score
@nt:
  rts

; ------------------------------------------------------------
;  Botellas con los sonidos de la cancion, y rivales
race_spawn:
  lda r_gap
  bne @riv
  lda play
  beq @bot                 ; sin musica salen igual
  lda g_trg
  ora g_trg+1
  beq @riv
@bot:
  ldx #16
@f:
  lda o_k,x
  beq @put
  inx
  inx
  cpx #24
  bne @f
  bra @riv
@put:
  stx r_i
  lda r_stage              ; menos espacio en cada etapa
  cmp #6
  bcc @g
  lda #6
@g:
  eor #$FF
  sec
  adc #10
  sta r_gap
  jsr random
  jsr random
  and #15
  ldx #RK_BOT
  cmp #1
  bne @kd
  ldx #RK_GOLD
@kd:
  txa
  ldx r_i
  sta o_k,x
  stz o_done,x
  jsr random
  and #7
  rep #$20
  and #$FF
  asl a
  tax
  lda r_pt
  clc
  adc #62
  and #511
  tay
  lda a:lanes,x
  jsr lane_pos
  ldx r_i
  lda r_dx
  sta o_x,x
  lda r_dy
  sta o_y,x
  sep #$20
@riv:
  lda r_rgap
  bne @x
  ldx #24
  lda o_k,x
  beq @r
  inx
  inx
  lda o_k,x
  bne @x
@r:
  stx r_i
  lda #14
  sta r_rgap
  jsr random
  jsr random
  and #3
  rep #$20
  and #$FF
  asl a
  tax
  lda a:rkinds,x
  ldy a:rspeeds,x
  ldx r_i
  sta o_k,x
  tya
  sta o_v,x
  stz o_done,x
  sep #$20
  jsr random
  and #7
  rep #$20
  and #$FF
  asl a
  tax
  lda a:lanes,x
  ldx r_i
  sta o_l,x
  lda r_pt
  lsr a
  clc
  adc #32
  xba
  and #$FF00
  sta o_s,x
  sep #$20
@x:
  rts

; ------------------------------------------------------------
;  Objetos: los rivales avanzan, y todo se pasa a coordenadas de camara
race_objs:
  ldx #26
@o:
  stx r_i
  lda o_k,x
  bne @live
  rep #$20
  lda #$7FFF
  sta o_z,x
  sep #$20
  jmp @n
@live:
  cmp #RK_SPK
  bcc @still
  jsr rival
@still:
  rep #$20
  ldx r_i
  lda o_x,x
  sec
  sbc r_cx
  cmp #$8000
  ror a
  sta r_dx
  lda o_y,x
  sec
  sbc r_cy
  cmp #$8000
  ror a
  sta r_dy
  ldx r_h
  lda r_dx
  jsr mulsin
  sta r_fwd
  ldx r_h
  lda r_dy
  jsr mulcos
  sta t0
  lda r_fwd
  sec
  sbc t0
  ldx r_i
  sta o_z,x
  bmi @side                ; detras de la camara: el costado no importa
  ldx r_h
  lda r_dx
  jsr mulcos
  sta r_fwd
  ldx r_h
  lda r_dy
  jsr mulsin
  clc
  adc r_fwd
  ldx r_i
  sta o_r,x
@side:
  sep #$20
  jsr touch
@n:
  ldx r_i
  dex
  dex
  jpl @o
  ; --- una pasada de burbuja: el orden casi no cambia entre cuadros
  rep #$20
  lda #CARZ
  sta o_z+28
  sep #$20
  lda #2
  sta t2
@pass:
  ldy #0
@s:
  lda a:r_ord,y
  rep #$20
  and #$FF
  tax
  lda o_z,x
  bpl @z1
  lda #$7FFF
@z1:
  sta t0
  sep #$20
  lda a:r_ord+1,y
  rep #$20
  and #$FF
  tax
  lda o_z,x
  bpl @z2
  lda #$7FFF
@z2:
  cmp t0
  sep #$20
  bcs @ok
  lda a:r_ord,y
  pha
  lda a:r_ord+1,y
  sta a:r_ord,y
  pla
  sta a:r_ord+1,y
@ok:
  iny
  cpy #NOBJ
  bne @s
  dec t2
  bne @pass
  rts

rival:                     ; avanza por su carril, interpolando entre puntos
  rep #$20
  ldx r_i
  lda g_st
  and #$FF
  beq @hold
  lda o_s,x
  clc
  adc o_v,x
  sta o_s,x
@hold:
  lda r_pt                 ; quedo muy atras o muy adelante?
  lsr a
  xba
  sta t0
  lda o_s,x
  sec
  sbc t0
  clc
  adc #10*256
  cmp #70*256
  bcc @in
  stz o_k,x
  lda #$8000
  sta o_x,x
@in:
  lda o_s,x
  and #$FF
  sta t3
  lda o_s,x
  xba
  and #$FF
  asl a
  tay
  phy
  lda o_l,x
  jsr lane_pos
  ldx r_i
  lda r_dx
  sta o_x,x
  lda r_dy
  sta o_y,x
  pla
  clc
  adc #2
  and #511
  tay
  lda o_l,x
  jsr lane_pos
  ldx r_i
  lda r_dx
  sec
  sbc o_x,x
  jsr mulfrac
  clc
  adc o_x,x
  sta o_x,x
  lda r_dy
  sec
  sbc o_y,x
  jsr mulfrac
  clc
  adc o_y,x
  sta o_y,x
  sep #$20
  rts

touch:                     ; choques, esquivadas y adelantamientos del objeto r_i
  ldx r_i
  lda o_k,x
  beq @x
  cmp #RK_TREE
  beq @x
  rep #$20
  lda o_z,x
  bmi @past
  cmp #110*32
  bcs @ahead
  cmp #68*32
  bcc @past
  cmp #92*32
  bcs @k
  lda #13*32               ; ancho del choque
  sta t0
  lda o_k,x
  cmp #RK_SPK
  bcc @w
  lda #20*32
  sta t0
@w:
  lda o_r,x
  bpl @p
  eor #$FFFF
  inc a
@p:
  cmp t0
  sep #$20
  bcc @hit
@x:
  rts
.a16
@k:
  sep #$20
  rts
.a16
@ahead:
  stz o_done,x
  sep #$20
  rts
.a16
@past:
  sep #$20
  lda o_done,x
  bne @gone
  inc o_done,x
  lda g_st
  cmp #1
  bne @x
  lda o_k,x
  cmp #RK_GOLD
  beq @x
  cmp #RK_SPK
  lda #1
  bcc @sc
  lda #5
@sc:
  jmp add_score
@gone:
  lda o_k,x                ; las botellas que pasaron liberan su lugar
  cmp #RK_SPK
  bcs @x
  lda o_z+1,x
  bmi @fr
  cmp #6                   ; 48 pixeles
  bcs @x
@fr:
  stz o_k,x
  rts
@hit:
  lda g_st
  cmp #1
  bne @x
  lda o_k,x
  cmp #RK_GOLD
  bne @ng
  stz o_k,x
  lda #150
  sta r_turbo
  lda #$20
  jsr fx
  ldx #t_turbo
  jsr race_say
  lda #10
  jmp add_score
@ng:
  lda r_inv
  bne @x
  stz r_turbo
  lda #70
  sta r_inv
  lda #18
  sta r_boom
  lda o_k,x
  cmp #RK_SPK
  bcs @car
  stz o_k,x
  lsr r_sp+1
  lsr r_sp+1
  lda #$50
  jmp fx
@car:
  lda #1                   ; chocado no cuenta como adelantado
  sta o_done,x
  lda #20
  cmp r_sp+1
  bcs @f
  sta r_sp+1
@f:
  lda #$02
  jmp fx

; ------------------------------------------------------------
;  Sprites, de cerca a lejos
race_draw:
  jsr oam_clear
  ldx #0
  stx oamx
  lda play                 ; los parlantes laten con cada negra
  eor #1
  bne @nb2
  lda vstep
  and #3
@nb2:
  sta r_beat
  ldy #0
@o:
  phy
  lda a:r_ord,y
  cmp #28
  bne @obj
  jsr draw_car
  bra @n
@obj:
  rep #$20
  and #$FF
  tax
  sep #$20
  lda o_k,x
  beq @n
  jsr draw_obj
@n:
  ply
  iny
  cpy #NOBJ+1
  bne @o
  rts

draw_car:
  lda r_boom
  beq @nb
  ldy #m_boom
  lda #$3C
  jsr @put
@nb:
  lda r_inv                ; parpadea despues de un choque
  and #4
  beq @v
  rts
@v:
  ldy #m_carb
  lda r_brk
  bne @go
  ldy #m_car
  lda r_tr+1
  bmi @l
  beq @go
  ldy #m_cart
  bra @go
@l:
  cmp #$FF
  beq @go
  ldy #m_carl
@go:
  lda #$30
@put:
  sta t1+1
  rep #$20
  lda #128
  sta t0
  sep #$20
  lda #188
  sta t2
  jmp meta

draw_obj:                  ; objeto X
  stx r_i
  rep #$20
  lda o_z,x
  jmi @no
  cmp #52*32
  jcc @no
  cmp #FARZ
  jcs @no
  lsr a
  lsr a
  lsr a
  lsr a
  lsr a
  tay                      ; z en pixeles
  lda o_r,x
  sta mb
  bpl @p
  eor #$FFFF
  inc a
@p:
  cmp #256*32
  jcs @no
  asl a
  asl a
  asl a
  sta ma                   ; |costado| 8.8
  phy
  tya
  asl a
  tay
  lda a:scalet,y
  sta t2                   ; escala 8.8
  ply
  jsr scalex
  cmp #192                 ; fuera de la pantalla
  bcs @no
  bit mb
  bpl @r
  eor #$FFFF
  inc a
@r:
  clc
  adc #128
  sta t0
  sep #$20
  lda a:ytab,y
  sta t2
  rep #$20
  tya
  lsr a
  lsr a
  tay
  sep #$20
  lda a:lodt,y
  sta t3
  ldx r_i
  lda o_k,x
  cmp #RK_SPK
  bne @pal
  lda r_beat
  bne @pal
  dec t2                   ; salto al ritmo
  dec t2
  lda #$3E                 ; paleta con los conos encendidos
  bra @m
.a16
@no:
  sep #$20
  rts
.a8
@pal:
  lda o_k,x
  rep #$20
  and #$FF
  tax
  sep #$20
  lda a:kpal,x
@m:
  sta t1+1
  ldx r_i
  lda o_k,x
  asl a
  asl a
  asl a
  ora t3
  rep #$20
  and #$FF
  asl a
  tax
  lda a:metas-16,x
  tay
  sep #$20
  jmp meta
; ma x t2 (8.8 los dos) -> A = t0, parte entera. Vuelve en 16 bits
scalex:
  sep #$20
  lda ma+1
  sta $4202
  lda t2+1
  sta $4203
  rep #$20
  nop
  nop
  lda $4216
  sta t0
  sep #$20
  lda t2
  sta $4203
  nop
  nop
  nop
  nop
  lda $4217
  jsr @add
  lda ma
  sta $4202
  lda t2+1
  sta $4203
  nop
  nop
  nop
  nop
  lda $4217
  jsr @add
  rep #$20
  lda t0
  rts
.a8
@add:
  clc
  adc t0
  sta t0
  bcc @ax
  inc t0+1
@ax:
  rts

; dibuja la lista Y en t0 (x, 16 bits), t2 (y), atributos t1+1
meta:
  lda $0000,y
  sta t3+1
  iny
@c:
  lda $0001,y
  clc
  adc t2
  cmp #224
  bcs @skip
  sta t2+1
  lda $0000,y
  rep #$20
  and #$FF
  cmp #$80
  bcc @p
  ora #$FF00
@p:
  clc
  adc t0
  cmp #256
  bcc @in
  cmp #65536-15
  bcc @skip16
@in:
  ldx oamx
  cpx #512
  bcs @skip16
  sep #$20
  sta OAM,x
  xba
  pha
  lda t2+1
  sta OAM+1,x
  lda $0002,y
  sta OAM+2,x
  lda $0003,y
  ora t1+1
  sta OAM+3,x
  pla
  beq @nx
  phy                      ; noveno bit de x
  rep #$20
  txa
  lsr a
  lsr a
  pha
  and #3
  tay
  pla
  lsr a
  lsr a
  tax
  sep #$20
  lda a:hibit,y
  ora OAMHI,x
  sta OAMHI,x
  ply
  ldx oamx
@nx:
  inx
  inx
  inx
  inx
  stx oamx
  bra @skip
.a16
@skip16:
  sep #$20
@skip:
  iny
  iny
  iny
  iny
  dec t3+1
  jne @c
  rts

; ------------------------------------------------------------
race_hud:
  lda #GRAY
  sta col
  ldx #1*64+2
  ldy #t_time
  jsr puts
  lda #WHITE
  sta col
  lda r_time
  cmp #10
  bcs @tc
  lda #RED
  sta col
  lda r_time
@tc:
  jsr put2
  inx
  inx
  lda #GRAY
  sta col
  ldy #t_score
  jsr puts
  lda #WHITE
  sta col
  rep #$20
  lda g_score
  sta t2
  sep #$20
  jsr put16
  inx
  inx
  lda #GREEN
  sta col
  lda r_sp+1               ; x 3
  sta t0
  asl a
  adc t0
  jsr putdec
  ldy #t_kmh
  jsr puts
  ldx #2*64+2
  lda #GRAY
  sta col
  ldy #t_stage
  jsr puts
  lda #WHITE
  sta col
  lda r_stage
  jsr put2
  inx
  inx
  lda #GRAY
  sta col
  ldy #t_best
  jsr puts
  lda #YELLOW
  sta col
  rep #$20
  lda g_best
  sta t2
  sep #$20
  jsr put16
  ; --- mensajes
  lda #YELLOW
  sta col
  ldx #5*64+18
  lda g_st
  bne @run
  lda r_cd                 ; 3, 2, 1
  ldy #0
@d:
  iny
  sec
  sbc #60
  beq @dd
  bcs @d
@dd:
  phy
  ldy #t_ready
  jsr puts
  ply
  tya
  ora #$30
  jsr putc
  ldy #t_clear+10
  jmp puts
@run:
  cmp #2
  bne @go
  lda #RED
  sta col
  ldy #t_timeup
  jsr puts
  lda #YELLOW
  sta col
  ldy #t_again2
  lda g_new
  beq @m2
  ldy #t_newrec
@m2:
  ldx #7*64+4
  jmp puts
@go:
  ldy #t_wrong
  lda r_wrong
  bne @p
  ldy #t_clear
  lda r_mt
  beq @p
  dec r_mt
  ldy r_msg
@p:
  jsr puts
  ldx #7*64+4
  ldy #t_blank
  jmp puts

; ------------------------------------------------------------
m7mode:  .byte 85,$01,1,$07,0
m7top:   .word $FFFF
hibit:   .byte 1,4,16,64
kpal:    .byte $30,$3A,$3C,$38,$36,$34,$32
r_bonus: .byte 32,30,28,26,24,22
lanes:   .word 65536-28,65536-18,65536-8,0,8,18,28,65536-13
rkinds:  .word RK_SPK,5,6,RK_SPK
rspeeds: .word 30,33,36,30
t_time:  .byte "TIME ",0
t_kmh:   .byte "KMH",0
t_stage: .byte "STAGE ",0
t_ready: .byte "  READY  ",0
t_go:    .byte "     GO!      ",0
t_check: .byte "NEXT CIRCUIT! ",0
t_turbo: .byte "    TURBO!    ",0
t_wrong: .byte "  WRONG WAY   ",0
t_clear: .byte "              ",0
t_timeup: .byte "   TIME UP    ",0
