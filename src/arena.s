; ============================================================
;  Bottle Arena: primera persona por trazado de rayos
;  64 columnas x 64 filas en un bufer de la RAM alta, ampliadas con el Modo 7.
;  Enemigos, parlantes y arma son sprites. Posiciones en celdas 8.8; rumbos como en la carrera.
; ============================================================
NE    = 9                  ; 0 jugador, 1-8 enemigos
NO    = 13                 ; 9-12 parlantes
EK_DEAD = 5                ; 1-4 enemigos, 5 explosion, 6 parlante
FBUF  = $7F0000

.ram
e_k:     .res NO*2
e_x:     .res NO*2
e_y:     .res NO*2
e_z:     .res NO*2
e_r:     .res NO*2
e_s:     .res NO*2         ; x en pantalla
e_v:     .res NO*2         ; a la vista
e_t:     .res NO*2
a_ord:   .res NO+1
a_h:     .res 2
a_i:     .res 2
a_dx:    .res 2
a_dy:    .res 2
a_sp:    .res 2
a_dt:    .res 2
a_last:  .res 1
a_turn:  .res 1
a_beat:  .res 1
a_step:  .res 1
a_hp:    .res 2
a_hurt:  .res 1
a_cool:  .res 1
a_shot:  .res 1
a_bob:   .res 1
a_kills: .res 1
a_wave:  .res 1
a_msg:   .res 2
a_mt:    .res 1
a_end:
a_buf:   .res 2            ; 0 o 1: bufer que se dibuja
a_show:  .res 2            ; el que se esta mandando a la VRAM
a_pend:  .res 1            ; mitades que faltan mandar
a_red:   .res 1
a_scr:   .res 21           ; HDMA: desplazamiento del texto y de la vista
a_zc:    .res 2            ; distancia del sprite, para taparlo con las paredes
zbuf:    .res 128
aramend:

.code
; ------------------------------------------------------------
arena_init:
  lda #$63
  sta $2101
  lda #$05                 ; textos en $5000, su mapa en $4000
  sta $210B
  lda #$40
  sta $2107
  lda #$11
  sta $212C
  stz $2130
  lda #$31                 ; el dano suma rojo a todo
  sta $2131
  lda #$E0
  sta $2132
  stz $211A
  lda #$80                 ; 2 pixeles de alto y 2.5 de ancho por punto
  sta $211B
  stz $211B
  stz $211C
  stz $211C
  stz $211D
  stz $211D
  lda #102
  sta $211E
  stz $211E
  stz $211F
  stz $211F
  stz $2120
  stz $2120
  ldx #$5000
  stx $2116
  ldx #GFX_BG_ADR
  ldy #GFX_BG_LEN
  lda #GFX_BG/65536
  jsr vram
  ldx #$6000
  stx $2116
  ldx #AR_T_ADR
  ldy #AR_T_LEN
  lda #AR_T/65536
  jsr vram
  jsr poll
  lda #128
  sta $2121
  ldx #AR_P_ADR
  ldy #256
  lda #AR_P/65536
  jsr cgram
  lda #80
  sta $2121
  ldx #AR_C_ADR
  ldy #96
  lda #AR_C/65536
  jsr cgram
  .if FX
  .else
  ; --- mapa del Modo 7: dos paginas de 16 x 8 tiles numerados por columna
  stz $2115
  ldx #0
@row:
  rep #$20
  txa
  xba
  lsr a                    ; fila x 128
  sta $2116
  sep #$20
  txa
  ldy #32
@col:
  sta $2118
  clc
  adc #8
  dey
  bne @col
  inx
  cpx #8
  bne @row
  lda #$80
  sta $2115
  .endif
  ; --- HDMA: 1 modo, 2 degradado, 3 desplazamiento, 4 sprites solo en la vista
  ldx #$0500
  stx $4310
  ldx #armode
  stx $4312
  ldx #$2103
  stx $4320
  ldx #argrad
  stx $4322
  ldx #$0D03
  stx $4330
  ldx #a_scr
  stx $4332
  ldx #$2C00
  stx $4340
  ldx #artm
  stx $4342
  stz $4314
  stz $4324
  stz $4334
  stz $4344
  .if FX
  jsr fx_init
  .endif
  ldx #20
@s:
  lda a:arscr,x
  sta a_scr,x
  dex
  bpl @s
  stz a_pend
  stz a_buf
  stz a_buf+1
  stz a_red
  ldy #0
  tya
@zb:
  sta a:zbuf,y
  iny
  cpy #128
  bne @zb

arena_new:
  ldx #e_k
@z:
  stz $0000,x
  inx
  cpx #a_end
  bne @z
  stz g_st
  stz g_score
  stz g_score+1
  stz g_new
  ldx #0
@o:
  txa
  asl a
  sta a_ord,x
  inx
  cpx #NO
  bne @o
  rep #$20
  lda #$0800
  sta e_x
  lda #$0D80
  sta e_y
  lda #100
  sta a_hp
  ldx #6                   ; un parlante en cada esquina
@t:
  lda #6
  sta e_k+18,x
  lda a:twx,x
  sta e_x+18,x
  lda a:twy,x
  sta e_y+18,x
  dex
  dex
  bpl @t
  sep #$20
  lda #1
  sta a_wave
  lda frame
  sta a_last
  lda #4
  jmp rec_get

; ------------------------------------------------------------
;  Un cuadro de juego
arena:
  lda frame                ; cuadros de video desde el anterior: el juego no depende de los fps
  sec
  sbc a_last
  cmp #7
  bcc @d
  lda #6
@d:
  cmp #0
  bne @d1
  inc a
@d1:
  sta a_dt
  lda frame
  sta a_last
  jsr a_time
  lda g_st
  beq @run
  lda g_wait
  sec
  sbc a_dt
  bcs @w
  lda #0
@w:
  sta g_wait
  bne @draw
  lda newl
  and #K_A
  beq @nb
  jsr arena_new
  bra @draw
@nb:
  lda new
  and #J_B
  beq @draw
  stz gmode
  rts
@run:
  jsr a_player
  jsr a_enemies
  jsr a_spawn
@draw:
  stz g_trg
  stz g_trg+1
  jsr poll
  .if FX
  jsr fx_render
  .else
  jsr a_render
  .endif
  jsr a_project
@wait:                     ; la VRAM todavia recibe la imagen anterior
  jsr poll
  lda a_pend
  bne @wait
  jsr a_sprites
  jsr a_hud
  ldx a_buf
  stx a_show
  lda a_buf
  eor #1
  sta a_buf
  lda #2+FX
  sta a_pend
  rts

a_time:                    ; contadores que bajan con el tiempo real
  ldx #0
@l:
  lda a:tmrs,x
  sta t0
  lda a:tmrs+1,x
  sta t0+1
  lda (t0)
  sec
  sbc a_dt
  bcs @s
  lda #0
@s:
  sta (t0)
  inx
  inx
  cpx #10
  bne @l
  lda play                 ; negra nueva: todos avanzan de golpe
  beq @x
  lda vstep
  cmp a_step
  beq @x
  sta a_step
  and #3
  bne @x
  lda #11
  sta a_beat
@x:
  rts

; ------------------------------------------------------------
a_player:
  lda pad                  ; giro, con un poco de inercia
  and #J_L+J_R
  bne @t
  stz a_turn
  bra @nt
@t:
  lda a_turn
  clc
  adc a_dt
  cmp #12
  bcc @t1
  lda #12
@t1:
  sta a_turn
  cmp #8                   ; empieza despacio para poder apuntar
  lda a_dt
  bcc @t2
  asl a
  clc
  adc a_dt
@t2:
  rep #$20
  and #$FF
  sta t0
  lda pad
  and #J_R
  bne @r
  lda a_h
  sec
  sbc t0
  bra @th
@r:
  lda a_h
  clc
  adc t0
@th:
  and #511
  sta a_h
  sep #$20
@nt:
  lda a_dt                 ; 14 / 256 de celda por cuadro
  asl a
  sta t0
  asl a
  asl a
  asl a
  sec
  sbc t0
  sta a_sp
  stz a_sp+1
  lda pad
  and #J_U
  beq @nu
  lda #0
  jsr @go
@nu:
  lda pad
  and #J_D
  beq @nd
  lda #2
  jsr @go
@nd:
  lda padl
  and #K_R
  beq @nr
  lda #1
  jsr @go
@nr:
  lda padl
  and #K_L
  beq @nl
  lda #3
  jsr @go
@nl:
  lda padl                 ; A mantenida sigue tirando
  and #K_A
  beq @x
  lda a_cool
  bne @x
  jmp a_fire
@x:
  rts
@go:                       ; paso hacia el rumbo + A cuartos de vuelta
  rep #$20
  and #3
  xba
  lsr a
  clc
  adc a_h
  and #511
  tax
  phx
  lda a_sp
  jsr mulsin
  sta a_dx
  plx
  lda a_sp
  jsr mulcos
  eor #$FFFF
  inc a
  sta a_dy
  sep #$20
  inc a_bob
  ldx #0
  jmp a_move

; mueve el objeto X en (a_dx, a_dy), un eje por vez para resbalar por las paredes
a_move:
  rep #$20
  lda e_x,x
  clc
  adc a_dx
  sta a_i
  ldy e_y,x
  lda #72                  ; radio
  bit a_dx
  bpl @p
  lda #65536-72
@p:
  clc
  adc a_i
  jsr @solid
  bne @nx
  lda a_i
  sta e_x,x
@nx:
  lda e_y,x
  clc
  adc a_dy
  sta a_i
  lda #72
  bit a_dy
  bpl @q
  lda #65536-72
@q:
  clc
  adc a_i
  tay
  lda e_x,x
  jsr @solid
  bne @ny
  lda a_i
  sta e_y,x
@ny:
  sep #$20
  rts
@solid:                    ; celda en A = x, Y = y; no Z si hay pared
.a16
  xba
  and #15
  sta t0
  tya
  and #$0F00
  lsr a
  lsr a
  lsr a
  lsr a
  ora t0
  tay
  lda a:amap,y
  and #$FF
  rts
.a8

; tiro: le da al enemigo a la vista mas cercano que este bajo la mira
a_fire:
  lda #15
  sta a_cool
  lda #9
  sta a_shot
  lda #$40
  jsr fx
  ldx #0
  stx a_i
  ldy #$7FFF
  sty t2
  ldx #2
@e:
  lda e_k,x
  beq @n
  cmp #EK_DEAD
  bcs @n
  lda e_v,x
  beq @n
  rep #$20
  lda e_z,x
  cmp t2
  bcs @n16
  lsr a
  lsr a
  lsr a
  tay
  lda e_s,x
  sec
  sbc #128
  bpl @p
  eor #$FFFF
  inc a
@p:
  sta t0
  sep #$20
  lda a:alod,y
  rep #$20
  and #$FF
  tay
  lda a:ahalf,y
  and #$FF
  cmp t0
  bcc @n16
  lda e_z,x
  sta t2
  stx a_i
@n16:
  sep #$20
@n:
  inx
  inx
  cpx #NE*2
  bne @e
  ldx a_i
  bne @hit
  rts
@hit:
  lda e_k,x
  pha
  lda #EK_DEAD
  sta e_k,x
  lda #14
  sta e_t,x
  lda #$90
  jsr fx
  pla
  rep #$20
  and #$FF
  tay
  sep #$20
  cpy #4                   ; la celeste devuelve energia
  bne @nh
  lda a_hp
  clc
  adc #20
  cmp #100
  bcc @hp
  lda #100
@hp:
  sta a_hp
@nh:
  lda a:apts-1,y
  sta t0
  lda play                 ; en la negra vale doble
  beq @one
  lda vstep
  and #3
  bne @one
  asl t0
  ldx #t_beat
  jsr a_say
@one:
  lda t0
  jsr add_score
  inc a_kills
  lda a_kills
  cmp #8
  bcc @x
  stz a_kills
  lda a_wave
  cmp #20
  bcs @x
  inc a_wave
  ldx #t_nwave
  jsr a_say
@x:
  rts

a_say:
  stx a_msg
  lda #60
  sta a_mt
  rts

; ------------------------------------------------------------
a_enemies:
  ldx #2
@e:
  stx r_i
  lda e_k,x
  jeq @n
  cmp #EK_DEAD
  bne @live
  lda e_t,x
  sec
  sbc a_dt
  bcs @t
  lda #0
@t:
  sta e_t,x
  jne @n
  stz e_k,x
  jmp @n
@live:
  rep #$20
  and #$FF
  tay
  sep #$20
  lda a_wave               ; velocidad: tipo + ronda / 2, triple en el golpe
  lsr a
  clc
  adc a:aspd-1,y
  sta t0
  lda a_beat
  beq @slow
  lda t0
  asl a
  adc t0
  sta t0
@slow:
  lda t0
  sta $4202
  lda a_dt
  sta $4203
  nop
  nop
  rep #$20
  nop
  lda $4216
  sta a_sp
  stz t3                   ; cuantos ejes estan cerca
  lda e_x
  sec
  sbc e_x,x
  jsr @axis
  sta a_dx
  lda e_y
  sec
  sbc e_y,x
  jsr @axis
  sta a_dy
  sep #$20
  jsr a_move
  lda t3
  cmp #2
  bne @n
  lda a_hurt               ; golpe al jugador
  bne @n
  lda #36
  sta a_hurt
  lda #$02
  jsr fx
  lda a_hp
  sec
  sbc #9
  beq @die
  bcs @hp
@die:
  lda #0
@hp:
  sta a_hp
  bne @n
  inc g_st
  lda #50
  sta g_wait
  lda #4
  jsr rec_put
  lda #$81
  jmp fx
@n:
  ldx r_i
  inx
  inx
  cpx #NE*2
  jne @e
  rts
.a16
@axis:                     ; A = diferencia -> paso con signo
  bmi @neg
  cmp #176
  bcs @far
  inc t3
  lda #0
  rts
@far:
  lda a_sp
  rts
@neg:
  cmp #65536-176
  bcc @fn
  inc t3
  lda #0
  rts
@fn:
  lda a_sp
  eor #$FFFF
  inc a
  rts
.a8

a_spawn:                   ; kick, snare y clap los hacen salir de un parlante
  lda play
  beq @x
  lda g_trg
  and #$13
  beq @x
  jsr random
  and #15
  sta t0
  lda a_wave
  clc
  adc #5
  cmp t0
  bcc @x
  lda a_wave               ; hasta ronda + 2 a la vez
  clc
  adc #2
  cmp #NE-1
  bcc @m
  lda #NE-1
@m:
  asl a
  rep #$20
  and #$FF
  tax
  sep #$20
@f:
  lda e_k,x
  beq @put
  dex
  dex
  bne @f
@x:
  rts
@put:
  phx
  jsr random
  jsr random
  and #15
  rep #$20
  and #$FF
  tay
  sep #$20
  lda a:akind,y
  sta e_k,x
  jsr random
  and #3
  asl a
  rep #$20
  and #$FF
  tay
  lda a:twx,y
  sta e_x,x
  lda a:twy,y
  sta e_y,x
  sep #$20
  plx
  rts

.if FX
.include "fx.s"
.else
; ------------------------------------------------------------
;  Paredes. Cada rayo recorre la grilla hasta chocar y llama a la columna compilada de su altura.
a_render:
  lda #TEX/65536
  sta tp+2
  rep #$20
  lda e_x
  and #$FF
  sta fx0
  eor #$FF
  sta fx1
  lda e_y
  and #$FF
  sta fy0
  eor #$FF
  sta fy1
  lda e_x+1
  and #$FF
  sta t0
  lda e_y+1
  and #$FF
  asl a
  asl a
  asl a
  asl a
  ora t0
  sta rcell
  lda a_h
  asl a
  asl a
  sta rh
  lda a_buf
  beq @b0
  lda #$2000
@b0:
  sta rbuf
  stz rc
  sep #$20
@group:
  phb
  lda #$7F
  pha
  plb
  rep #$20
@col:
  ldx rc
  lda rh
  clc
  adc f:ROFF,x
  and #2047
  sta ra
  asl a
  tax
  lda f:RDEL,x
  sta rdx
  lda f:RDEL+1024,x
  sta rdy
  ; --- primera linea vertical y horizontal de la grilla
  ldy #1
  lda fx1
  ldx ra
  cpx #1024
  bcc @xr
  ldy #$FFFF
  lda fx0
@xr:
  sty rsx
  sta mf
  lda rdx
  jsr amul
  sta rx
  ldy #16
  lda ra
  sec
  sbc #512
  cmp #1024
  lda fy1
  bcc @yd
  ldy #65536-16
  lda fy0
@yd:
  sty rsy
  sta mf
  lda rdy
  jsr amul
  sta ry
  ldx rcell
@d:
  lda rx
  cmp ry
  bcs @y
  sta rd
  adc rdx
  sta rx
  txa
  clc
  adc rsx
  tax
  lda f:amap,x
  and #$FF
  beq @d
  sta rt
  ldx ra                   ; cara este u oeste: la textura sigue la y
  lda f:RSIN+512,x
  and #$FF
  sta mf
  lda rd
  jsr amul
  bit rsy
  bpl @p1
  eor #$FFFF
  inc a
@p1:
  clc
  adc fy0
  ldy #0
  bra @hit
@y:
  lda ry
  sta rd
  clc
  adc rdy
  sta ry
  txa
  clc
  adc rsy
  tax
  lda f:amap,x
  and #$FF
  beq @d
  sta rt
  ldx ra
  lda f:RSIN,x
  and #$FF
  sta mf
  lda rd
  jsr amul
  bit rsx
  bpl @p2
  eor #$FFFF
  inc a
@p2:
  clc
  adc fx0
  ldy #1                   ; las caras norte y sur van un tono mas oscuras
@hit:
  and #$F8
  asl a
  asl a
  asl a
  sta tp
  sty rs
  ldx rc
  lda f:RCOS,x
  sta mf
  lda rd
  jsr amul
  ldx rc
  sta f:zbuf,x
  sta rd
  xba                      ; tono: distancia / 3 celdas aprox.
  and #$FF
  lsr a
  lsr a
  clc
  adc rs
  cmp #4
  bcc @sh
  lda #3
@sh:
  sta rs
  lda rt
  dec a
  asl a
  asl a
  ora rs
  xba
  asl a
  asl a
  asl a
  ora tp
  ora #$8000
  sta tp
  lda rd
  lsr a
  lsr a
  lsr a
  and #$07FE
  tax
  lda f:RHGT,x
  tax
  lda f:scal,x
  sta jp
  lda f:scal+1,x
  sta jp+1
  ldx rc
  lda f:acol,x
  clc
  adc rbuf
  tax
  jsl BASE+ajump
  lda rc
  inc a
  inc a
  sta rc
  bit #31
  beq @gend
  jmp @col
@gend:
  sep #$20
  plb
  jsr poll
  lda rc
  cmp #128
  jne @group
  rts

ajump:
  jml [jp]

amul:                      ; A x mf / 256
.a16
  sta mv
  and #$FF
  xba
  ora mf
  sta f:$004202
  lda mv
  and #$FF00
  ora mf
  tay
  lda f:$004216
  xba
  and #$FF
  sta mr
  tya
  sta f:$004202
  nop
  nop
  nop
  clc
  lda f:$004216
  adc mr
  rts
.a8

.endif
; ------------------------------------------------------------
;  Objetos a coordenadas de camara
a_project:
  ldx #NO*2-2
@o:
  stx r_i
  stz e_v,x
  stz e_v+1,x
  lda e_k,x
  bne @on
  rep #$20
  lda #$7FFF
  sta e_z,x
  sep #$20
  jmp @n
@on:
  rep #$20
  lda e_x,x
  sec
  sbc e_x
  sta r_dx
  lda e_y,x
  sec
  sbc e_y
  sta r_dy
  ldx a_h
  lda r_dx
  jsr mulsin
  sta r_fwd
  ldx a_h
  lda r_dy
  jsr mulcos
  sta t0
  lda r_fwd
  sec
  sbc t0
  ldx r_i
  sta e_z,x
  bpl @front
  lda #$7FFF
  sta e_z,x
  jmp @no
@front:
  cmp #90
  bcc @no
  lsr a
  lsr a
  and #$FFFE
  tay
  lda a:ascale,y
  sta t2
  ldx a_h
  lda r_dx
  jsr mulcos
  sta r_fwd
  ldx a_h
  lda r_dy
  jsr mulsin
  clc
  adc r_fwd
  sta mb
  bpl @p
  eor #$FFFF
  inc a
@p:
  cmp #2000
  bcs @no
  asl a
  asl a
  asl a
  asl a
  asl a
  sta ma
  jsr scalex
  cmp #200
  bcs @no
  bit mb
  bpl @r
  eor #$FFFF
  inc a
@r:
  clc
  adc #128
  ldx r_i
  sta e_s,x
  cmp #256                 ; el centro queda tapado?
  bcs @edge
  lsr a
  and #$FFFE
  tay
  lda a:zbuf,y
  cmp e_z,x
  bcc @edge
  sep #$20
  lda #1
  sta e_v,x
  bra @n
.a16
@edge:
  sep #$20
  lda #0
  sta e_v,x
  lda #1
  sta e_v+1,x
  bra @n
.a16
@no:
  sep #$20
  ldx r_i
  stz e_v+1,x
  bra @n2
@n:
  ldx r_i
  lda e_v,x
  ora e_v+1,x
  sta e_v+1,x              ; +1: puede verse algo del sprite
@n2:
  dex
  dex
  beq @sort
  jmp @o
@sort:
  lda #2
  sta t2
@pass:
  ldy #1
@s:
  lda a:a_ord,y
  rep #$20
  and #$FF
  tax
  lda e_z,x
  sta t0
  sep #$20
  lda a:a_ord+1,y
  rep #$20
  and #$FF
  tax
  lda e_z,x
  cmp t0
  sep #$20
  bcs @ok
  lda a:a_ord,y
  pha
  lda a:a_ord+1,y
  sta a:a_ord,y
  pla
  sta a:a_ord+1,y
@ok:
  iny
  cpy #NO-1
  bne @s
  dec t2
  bne @pass
  rts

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

; ------------------------------------------------------------
a_sprites:
  jsr oam_clear
  ldx #0
  stx oamx
  stx a_zc
  rep #$20
  lda #128
  sta t0
  sep #$20
  lda g_st
  bne @objs
  ; --- mira
  lda #$3E
  sta t1+1
  ldy #ma_aim0
  lda #112
  sta t2
  jsr meta
  lda a_shot
  beq @gun
  cmp #5
  bcc @gun
  lda #132-10*FX
  sta t2
  ldy #ma_fire0
  jsr meta
@gun:
  lda a_bob                ; se mece al caminar y retrocede al tirar
  lsr a
  lsr a
  rep #$20
  and #7
  tay
  sep #$20
  lda a:abob,y
  clc
  adc a_shot
  adc #192-10*FX
  sta t2
  lda #$30
  sta t1+1
  ldy #ma_gun0
  jsr meta
@objs:
  ldy #1
@o:
  phy
  lda a:a_ord,y
  rep #$20
  and #$FF
  tax
  sep #$20
  lda e_v+1,x
  beq @n
  jsr a_obj
@n:
  ply
  iny
  cpy #NO
  bne @o
  rts

a_obj:
  rep #$20
  lda e_s,x
  sta t0
  lda e_z,x
  sta a_zc
  lsr a
  lsr a
  lsr a
  tay
  sep #$20
  lda a:abase,y
  sta t2
  lda a:alod,y
  sta t3
  lda e_k,x
  cmp #EK_DEAD
  beq @boom
  bcs @tower
  asl a                    ; paletas 1 a 4
  ora #$30
  sta t1+1
  lda frame                ; pasos: se dan vuelta como en un espejo
  lsr a
  lsr a
  lsr a
  sta t1
  txa
  lsr a
  clc
  adc t1
  and #1
  bra @go
@boom:
  lda t2                   ; a media altura
  sec
  sbc #16
  sta t2
  lda #$3E
  sta t1+1
  ldy #ma_fire0
  jmp meta
@tower:
  lda #$3A
  sta t1+1
  lda a_beat
  beq @still
  lda #$3C                 ; late con la negra: conos encendidos y un tamano mas
  sta t1+1
  lda t3
  beq @still
  dec t3
@still:
  lda #2
@go:
  asl a
  asl a
  asl a
  ora t3
  rep #$20
  and #$FF
  asl a
  tax
  lda a:ametas,x
  tay
  sep #$20
  jmp meta

; ------------------------------------------------------------
a_hud:
  lda a_hurt               ; rojo mientras duele
  lsr a
  lsr a
  sta a_red
  lda #GRAY
  sta col
  ldx #1*64+2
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
  ldx #25*64+2
  lda #GRAY
  sta col
  ldy #t_hp
  jsr puts
  stz t3                   ; barra de 10 luces
@b:
  lda #GRAY
  sta col
  lda t3
  cmp a_hp
  bcs @bo
  lda #GREEN
  ldy a_hp
  cpy #51
  bcs @bc
  lda #YELLOW
  cpy #26
  bcs @bc
  lda #RED
@bc:
  sta col
@bo:
  lda #(BAR+32)&255
  jsr putc
  lda t3
  clc
  adc #10
  sta t3
  cmp #100
  bne @b
  lda #GRAY
  sta col
  ldy #t_wave2
  jsr puts
  lda #WHITE
  sta col
  lda a_wave
  jsr put2
  ; --- mensajes
  ldx #2*64+2
  lda #YELLOW
  sta col
  ldy #t_blank
  lda g_st
  beq @run
  lda #RED
  sta col
  ldy #t_over2
  jsr puts
  lda #YELLOW
  sta col
  ldy #t_again2
  lda g_new
  beq @m
  ldy #t_newrec
  bra @m
@run:
  lda a_mt
  beq @nm
  ldy a_msg
@nm:
  jsr puts
  ldy #t_blank
  lda play
  bne @m
  ldy #t_pstart
@m:
  ldx #26*64+4
  jmp puts

.if FX
.else
; ------------------------------------------------------------
;  En el vblank: media imagen por cuadro; con la segunda cambian pagina, sprites y textos a la vez
arena_nmi:
  lda a_red
  ora #$20
  sta $2132
  lda a_pend
  bne @go
  rts
@go:
  stz $4300
  lda #$19                 ; bytes altos: puntos del Modo 7
  sta $4301
  lda #$7F
  sta $4304
  lda a_show               ; origen y destino: $2000 por bufer, media parte cada vez
  asl a
  asl a
  asl a
  asl a
  asl a
  ldy #0
  pha
  lda a_pend
  and #1
  asl a
  asl a
  asl a
  asl a
  ora 1,s
  stz $4302
  sta $4303
  stz $2116
  sta $2117
  pla
  ldy #4096
  sty $4305
  lda #1
  sta $420B
  dec a_pend
  beq @flip
  rts
@flip:
  lda a_show
  sta a_scr+7
  sta a_scr+12
  ldx #$0000
  stx $2102
  ldx #OAM
  stx $4302
  stz $4304
  ldx #544
  stx $4305
  lda #$04
  sta $4301
  lda #1
  sta $420B
  ldx #$4000
  stx $2116
  ldx #MAP
  ldy #256
  lda #0
  jsr vram
  ldx #$4300
  stx $2116
  ldx #MAP+24*64
  ldy #256
  lda #0
  jsr vram
  lda #$1E
  sta $420C
  lda #$0F
  sta $2100
  rts

.endif
; ------------------------------------------------------------
armode:  .byte 32,$01,127,$07,33,$07,1,$01,0
.if FX
artm:    .byte 48,$01,127,$13,1,$13,1,$01,0,0,0
arwin:   .byte 48,0,255,127,16,239,1,16,239,1,0,255,0
.else
artm:    .byte 32,$01,127,$11,33,$11,1,$01,0
.endif
arscr:   .byte 32,0,0,$FF,$FF,127,0,0,$E0,$FF,33,0,0,$E0,$FF,1,0,0,$FF,$FF,0
tmrs:    .word a_beat, a_hurt, a_cool, a_shot, a_mt
twx:     .word $01A0,$0E60,$01A0,$0E60
twy:     .word $01A0,$01A0,$0E60,$0E60
aspd:    .byte 4,6,8,5
apts:    .byte 1,2,10,3
akind:   .byte 1,1,1,1,1,1,1,1,2,2,2,2,4,4,3,1
ahalf:   .byte 22,17,13,10,9,8,7,6
abob:    .byte 0,1,2,3,3,2,1,0
t_hp:    .byte "HEALTH ",0
t_wave2: .byte "  WAVE ",0
t_beat:  .byte "      ON THE BEAT X2      ",0
t_nwave: .byte "        NEXT WAVE!        ",0
t_over2: .byte "        GAME OVER         ",0
