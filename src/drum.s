; ------------------------------------------------------------ INS: instrumentos y sinte de percusion
;  Con el kit SYN, los instrumentos 8 a 15 son los sonidos de las 8 filas de bateria.
;  Los controles salen de una tabla de 8 bytes: parametro, columna, renglon, tipo, arriba, abajo y texto.
;  Tipos: 0 lista, 1 pote, 2 fader, 3 onda del instrumento, 4 onda del sinte, 5 ruido.
C_X = 1
C_Y = 2
C_K = 3
C_U = 4
C_D = 5
C_T = 6
CTLB = CTL/65536

ins_fix:                   ; fuera del kit SYN solo hay 8 instrumentos
  lda f:S_KIT
  cmp #3
  beq @x
  lda cins
  cmp #8
  bcc @x
  and #7
  sta cins
  stz cpar
  jsr ins_clr
@x:
  rts
ins_clr:                   ; de un editor al otro: limpia los renglones 4 a 24
  rep #$20
  ldx #4*64
  lda #0
@z:
  sta MAP,x
  inx
  inx
  cpx #25*64
  bne @z
  sep #$20
  rts

ins_ctl:                   ; Y = control elegido
  lda cpar
ins_ct:                    ; Y = control A del editor a la vista
  rep #$20
  and #$FF
  asl a
  asl a
  asl a
  tay
  sep #$20
  lda cins
  cmp #8
  rep #$20
  tya
  bcs @d
  adc #ct_ins
  bra @g
@d:
  adc #ct_drum-1           ; el acarreo esta puesto
@g:
  tay
  sep #$20
  rts
ctl_box:                   ; v0 y v1 = renglon y columna del texto; A = largo del resalte
  lda C_Y,y
  sta v0
  lda C_X,y
  sta v1
  lda C_K,y
  beq @l
  lda #4
  rts
@l:
  lda #7
  rts

in_ins:
  lda newl
  and #K_L
  beq @nl
  lda cins
  dec a
  bra @si
@nl:
  lda newl
  and #K_R
  beq @nr
  lda cins
  inc a
@si:
  and #15                  ; 8 a 15: el sinte de percusion, solo con su kit
  pha
  eor cins
  and #8
  beq @same
  stz cpar
  jsr ins_clr
@same:
  pla
  sta cins
  inc dirty
@nr:
  jsr ins_fix
  lda newl
  and #K_A
  beq @na
  jsr ins_hear
@na:
  lda new
  and #J_U+J_D+J_L+J_R
  bne @pad
  rts
@pad:
  inc dirty
  jsr ins_ctl
  lda pad
  and #J_B
  bne @turn
  lda new
  and #J_U
  beq @nu
  lda C_U,y
  bra @mv
@nu:
  lda new
  and #J_D
  beq @lr
  lda C_D,y
@mv:
  sta cpar
  rts
@lr:
  lda C_K,y                ; en una lista, izquierda y derecha ya la cambian
  beq @turn
  lda new
  and #J_R
  beq @le
  lda cpar
  inc a
  bra @try
@le:
  lda cpar
  dec a
@try:                      ; al de al lado, sin salir de la fila
  bmi @x
  pha
  lda C_Y,y
  sta t1
  lda 1,s
  jsr ins_ct
  lda C_Y,y
  cmp t1
  bne @no
  lda C_K,y
  beq @no
  pla
  sta cpar
@x:
  rts
@no:
  pla
  rts
@turn:
  lda C_K,y
  bne @val
  jmp dr_pick
@val:
  lda $0000,y
  jsr ins_get
  sta t1
  lda new
  and #J_R+J_U
  beq @dn
  lda t1
  cmp v1
  bcs @x
  inc a
  jmp ins_set
@dn:
  lda t1
  beq @x
  dec a
  jmp ins_set

ins_hear:
  lda cins
  cmp #8
  bcc @mel
  jmp dr_hear
@mel:
  lda play
  bne @x
  lda cins
  sta a2
  bne @syn
  lda #$14                 ; el 0 suena en la pista de bajo
  sta ac
  lda lastn
  bra @go
@syn:
  lda #$15
  sta ac
  lda lastn+1
@go:
  sta a1
  jmp apu
@x:
  rts

dr_src:                    ; X = sonido de la fila t0 en el banco A
  asl a
  asl a
  asl a
  ora t0
  rep #$20
  and #$FF
  asl a
  asl a
  asl a
  tax
  sep #$20
  rts
dr_dst:                    ; Y = lugar en S_INST de la fila t0
  lda t0
  asl a
  asl a
  asl a
  ora #128
  rep #$20
  and #$FF
  tay
  sep #$20
  rts
dr_fila:                   ; X = fila t0
  lda t0
  rep #$20
  and #$FF
  tax
  sep #$20
  rts
dr_load:                   ; fila t0 con el preset A: copia y manda
  pha
  jsr dr_fila
  lda 1,s
  sta f:S_DSND,x
  jsr dr_dst
  pla
  jsr dr_src
  lda #8
  sta t2
@c:
  lda f:DRUMS,x
  phx
  tyx
  sta f:S_INST,x
  jsr dr_send
  plx
  inx
  iny
  dec t2
  bne @c
  rts
dr_bank:                   ; las 8 filas con el banco A
  sta f:S_DBANK
  lda #DRMARK
  sta f:S_DMARK
  stz t0
@l:
  lda f:S_DBANK
  jsr dr_load
  inc t0
  lda t0
  cmp #8
  bne @l
  rts

dr_pick:                   ; izquierda y derecha en los renglones BANK y SOUND
  lda #J_R+J_U
  sta v0
  lda #J_L+J_D
  sta v1
  lda #NDRUM
  sta v2
  lda cpar
  bne @snd
  lda f:S_DBANK
  jsr wrap
  jsr dr_bank
  bra dr_hear
@snd:
  lda cins
  and #7
  sta t0
  jsr dr_fila
  lda f:S_DSND,x
  jsr wrap
  pha
  lda cins
  and #7
  sta t0
  pla
  jsr dr_load
dr_hear:                   ; lo hace sonar, con la musica parada
  lda play
  bne @x
  lda cins
  jsr bitof
  sta a1
  sta a2
  lda #$13
  sta ac
  jmp apu
@x:
  rts

dr_same:                   ; Z si la fila t0 sigue igual a su preset
  jsr dr_fila
  lda f:S_DSND,x
  jsr dr_src
  jsr dr_dst
  lda #7
  sta t2
@c:
  lda f:DRUMS,x
  phx
  tyx
  cmp f:S_INST,x
  bne @no
  plx
  inx
  iny
  dec t2
  bne @c
  lda #0
  rts
@no:
  plx
  lda #1
  rts

name8:                     ; escribe el nombre A de la lista Y (8 bytes cada uno)
  sty t2
  rep #$20
  and #$FF
  asl a
  asl a
  asl a
  clc
  adc t2
  tay
  sep #$20
  jmp puts

; dibuja la forma A (3 x 4 tiles, color col) en el renglon v0, columna v1
shape:
  rep #$20
  and #$FF
  asl a
  asl a
  asl a
  sta t2
  asl a
  clc
  adc t2
  adc #CTL_ADR
  sta sp3
  sep #$20
  lda #CTLB
  sta sp3+2
  jsr at_v
  ldy #0
@r:
  lda #3
  sta t2
@c:
  lda [sp3],y
  sta MAP,x
  iny
  lda [sp3],y
  ora col
  sta MAP+1,x
  iny
  inx
  inx
  dec t2
  bne @c
  rep #$20
  txa
  clc
  adc #64-6
  tax
  sep #$20
  cpy #24
  bne @r
  rts
at_v:                      ; X = renglon v0, columna v1
  lda v0
  rep #$20
  and #$FF
  xba
  lsr a
  lsr a
  sta t2
  lda v1
  and #$FF
  asl a
  adc t2
  tax
  sep #$20
  rts

; control Y con el valor A (0 a v1): texto, dibujo y numero. En un dibujo de onda, A = numero de forma y t1 = nombre
ctl_draw:
  sta t1
  phy
  jsr ctl_txt
  ply
  phy
  lda v1
  sta t1+1
  lda C_K,y
  pha
  lda C_X,y
  inc a
  sta v1
  lda C_Y,y
  inc a
  sta v0
  lda t1                   ; de 0-maximo a 0-15
  pha
  lda t1+1
@h:
  cmp #16
  bcc @s
  lsr a
  pha
  lda 2,s
  lsr a
  sta 2,s
  pla
  bra @h
@s:
  cmp #7
  bne @n7
  lda 1,s
  beq @ok
  asl a
  inc a
  sta 1,s
  bra @ok
@n7:
  cmp #6
  beq @x25
  cmp #3
  bne @ok
  lda 1,s
  asl a
  asl a
  adc 1,s
  sta 1,s
  bra @ok
@x25:
  lda 1,s                  ; 1 a 6: 0 a 15
  dec a
  sta 1,s
  asl a
  adc 1,s
  sta 1,s
@ok:
  pla
  sta t0
  pla
  cmp #2
  bne @k
  lda t0
  ora #16
  bra @g
@k:
  lda t0
@g:
  jsr shape
  lda #YELLOW
  sta col
  lda v0
  clc
  adc #4
  sta v0
  jsr at_v
  lda t1
  jsr put2
  ply
  rts
ctl_txt:                   ; texto del control Y, con su color
  lda C_Y,y
  sta v0
  lda v1
  pha
  lda C_X,y
  sta v1
  jsr at_v
  pla
  sta v1
  rep #$20
  lda C_T,y
  tay
  sep #$20
  lda $0000,y
  sta col
  iny
  jmp puts

draw_ins:
  jsr ins_fix
  lda stage
  cmp #2
  bne @low
  lda #4
  jsr row_ptr
  lda #WHITE
  sta col
  lda cins
  cmp #8
  bcs @dt
  ldy #t_ins
  jsr puts
  lda cins
  ora #$30
  jsr putc
  inx
  inx
  inx
  inx
  lda #YELLOW
  sta col
  ldy #t_bpc
  lda f:S_KIT
  cmp #2
  bne @b
  ldy #t_bchip
@b:
  jsr puts
  lda #0
  ldy #5
  bra @go
@dt:
  ldy #t_dsyn
  jsr puts
  lda #YELLOW
  sta col
  lda cins
  and #7
  sta t0
  asl a
  asl a
  adc t0
  rep #$20
  and #$FF
  clc
  adc #t_names
  tay
  sep #$20
  jsr puts
  lda #0
  ldy #8
  bra @go
@low:
  lda cins
  cmp #8
  bcs @dl
  lda #5
  ldy #10
  bra @go
@dl:
  lda #8
  ldy #13
@go:
  sta t3
  tya
  sta t3+1
@p:
  jsr poll
  lda t3
  jsr ins_ct
  lda C_K,y
  bne @ctl
  jsr dr_list
  bra @next
@ctl:
  cmp #3
  bcs @wav
  lda $0000,y
  jsr ins_get
  jsr ctl_draw
  bra @next
@wav:
  jsr wav_draw
@next:
  inc t3
  lda t3
  cmp t3+1
  bne @p
  rts

wav_draw:                  ; Y = control de onda: dibujo y nombre
  phy
  jsr ctl_txt
  ply
  phy
  lda C_X,y
  sta v0
  phy
  lda $0000,y
  jsr ins_get
  sta t1
  ply
  lda C_K,y
  rep #$20
  and #$FF
  tax
  sep #$20
  cpx #3
  bne @n3
  lda t1
  rep #$20
  and #$FF
  tax
  sep #$20
  lda a:wv_ins,x
  bra @s
@n3:
  lda t1
  cpx #4
  beq @s
  ora #8
@s:
  sta t1
  lda C_X,y
  inc a
  sta v1
  lda C_Y,y
  inc a
  sta v0
  lda t1
  clc
  adc #32
  jsr shape
  lda v0
  clc
  adc #4
  sta v0
  dec v1
  jsr at_v
  lda #YELLOW
  sta col
  lda t1
  ldy #t_wv
  jsr name8
  ply
  rts

dr_list:                   ; BANK y SOUND
  phy
  jsr ctl_txt
  ply
  inx
  inx
  lda #YELLOW
  sta col
  lda $0000,y
  bne @n1
  lda f:S_DBANK
  ldy #t_dbank
  jmp name8
@n1:
  phx                      ; preset de esta fila, con * si fue editado
  lda cins
  and #7
  sta t0
  jsr dr_same
  sta v0
  jsr dr_fila
  lda f:S_DSND,x
  plx
  ldy #t_dbank
  jsr name8
  lda v0
  beq @e
  lda #'*'
  bra @p
@e:
  lda #' '
@p:
  jmp putc

; ------------------------------------------------------------ caja de FX, en MIX
fx_ctl:                    ; Y = control elegido
  lda cmix
  sec
  sbc #11
fx_ct:
  rep #$20
  and #$FF
  asl a
  asl a
  asl a
  adc #ct_fx
  tay
  sep #$20
  rts
fx_find:                   ; A = preset que coincide con los valores, o NFX
  ldx #0
@p:
  rep #$20
  lda f:S_PARM+33
  cmp a:fxp,x
  bne @n
  lda f:S_PARM+35
  cmp a:fxp+2,x
@n:
  sep #$20
  beq @x
  inx
  inx
  inx
  inx
  cpx #NFX*4
  bne @p
@x:
  rep #$20
  txa
  lsr a
  lsr a
  sep #$20
  rts

in_fx:
  lda new
  and #J_U+J_D+J_L+J_R
  bne @go
  rts
@go:
  inc dirty
  jsr fx_ctl
  lda pad
  and #J_B
  bne @turn
  lda new
  and #J_U
  beq @nu
  lda #10
  bra @mv
@nu:
  lda new
  and #J_D
  beq @lr
  lda #0
@mv:
  sta cmix
  rts
@lr:
  lda new
  and #J_R
  beq @le
  lda cmix
  cmp #15
  bcs @x
  inc cmix
@x:
  rts
@le:
  lda cmix
  cmp #12
  bcc @x
  dec cmix
  rts
@turn:
  lda cmix
  cmp #11
  bne @val
  lda #J_R+J_U             ; preset
  sta v0
  lda #J_L+J_D
  sta v1
  lda #NFX
  sta v2
  jsr fx_find
  cmp #NFX
  bcc @w
  lda new                  ; desde CUSTOM se entra por el primero o por el ultimo
  and #J_R+J_U
  beq @w0
  lda #NFX-1
  bra @w
@w0:
  lda #0
@w:
  jsr wrap
  rep #$20
  and #$FF
  asl a
  asl a
  tay
  ldx #33
  sep #$20
@c:
  lda fxp,y
  sta f:S_PARM,x
  phx
  phy
  jsr mix_send
  ply
  plx
  iny
  inx
  cpx #37
  bne @c
  rts
@val:
  lda $0000,y
  rep #$20
  and #$FF
  tax
  sep #$20
  lda C_D,y                ; maximo
  sta v2
  lda C_U,y                ; minimo
  sta v1
  lda new
  and #J_R+J_U
  beq @dn
  lda f:S_PARM,x
  cmp v2
  bcs @x
  inc a
  bra @st
@dn:
  lda f:S_PARM,x
  cmp v1
  jeq @x
  dec a
@st:
  sta f:S_PARM,x
  jmp mix_send

draw_fx:
  ldy #ct_fx
  jsr ctl_txt
  jsr fx_find
  pha
  lda #21
  sta v0
  lda #1
  sta v1
  jsr at_v
  lda #YELLOW
  sta col
  pla
  ldy #t_fxn
  jsr name8
  lda #1
  sta t3
@p:
  lda t3
  jsr fx_ct
  lda $0000,y
  rep #$20
  and #$FF
  tax
  sep #$20
  lda C_D,y
  sta v1
  lda f:S_PARM,x
  jsr ctl_draw
  inc t3
  lda t3
  cmp #5
  bne @p
  rts

; byte, corrimiento, maximo
dr_tab:  .byte 0,0,7,0, 1,0,63,0, 2,0,63,0, 3,0,15,0, 3,4,15,0, 4,0,15,0
         .byte 5,6,3,0, 5,0,31,0, 6,0,15,0, 4,4,15,0, 6,4,3,0
ct_ins:
         .byte 0,2,7,3,5,5
         .word l_wave
         .byte 1,7,7,1,6,6
         .word l_tone
         .byte 2,12,7,1,7,7
         .word l_to
         .byte 3,17,7,1,8,8
         .word l_glide
         .byte 9,22,7,1,9,9
         .word l_vib
         .byte 4,2,16,2,0,0
         .word l_att
         .byte 5,7,16,2,1,1
         .word l_dec
         .byte 6,12,16,2,2,2
         .word l_sus
         .byte 7,17,16,2,3,3
         .word l_fade
         .byte 8,22,16,2,4,4
         .word l_vol
ct_drum:
         .byte 0,1,6,0,8,1
         .word l_bank
         .byte 1,1,7,0,0,2
         .word l_sound
         .byte 2,1,9,4,1,8
         .word l_wave
         .byte 3,6,9,1,1,9
         .word l_tune
         .byte 4,11,9,1,1,10
         .word l_sweep
         .byte 5,16,9,1,1,11
         .word l_time
         .byte 6,21,9,1,1,12
         .word l_dec
         .byte 7,26,9,2,1,12
         .word l_lev
         .byte 8,1,17,5,2,0
         .word l_noise
         .byte 9,6,17,1,3,0
         .word l_color
         .byte 10,11,17,1,4,0
         .word l_ndec
         .byte 11,16,17,2,5,0
         .word l_nlev
         .byte 12,21,17,1,6,0
         .word l_burst
ct_fx:                     ; en estos, minimo y maximo en lugar de arriba y abajo
         .byte 0,1,18,0,0,0
         .word l_fx
         .byte 33,10,18,1,0,15
         .word l_fxv
         .byte 34,15,18,1,0,15
         .word l_fxr
         .byte 35,20,18,1,1,6
         .word l_time
         .byte 36,25,18,1,0,3
         .word l_fxt
l_wave: .byte BLUE,"WAVE",0
l_tone: .byte BLUE,"TONE",0
l_to: .byte BLUE,"  TO",0
l_glide: .byte BLUE,"GLID",0
l_vib: .byte RED,"VIBR",0
l_att: .byte WHITE," ATK",0
l_dec: .byte WHITE," DEC",0
l_sus: .byte WHITE," SUS",0
l_fade: .byte WHITE,"FADE",0
l_vol: .byte RED," VOL",0
l_bank: .byte WHITE,"BANK   ",0
l_sound: .byte WHITE,"SOUND  ",0
l_tune: .byte BLUE,"TUNE",0
l_sweep: .byte BLUE,"SWEP",0
l_time: .byte BLUE,"TIME",0
l_lev: .byte RED," LEV",0
l_noise: .byte YELLOW,"NOIS",0
l_color: .byte YELLOW,"COLR",0
l_ndec: .byte YELLOW," DEC",0
l_nlev: .byte RED," LEV",0
l_burst: .byte YELLOW,"BRST",0
l_fx: .byte BLUE,"FX BOX",0
l_fxv: .byte RED," LEV",0
l_fxr: .byte BLUE,"REPT",0
l_fxt: .byte YELLOW,"TONE",0
wv_ins:  .byte 4,3,5,2      ; dibujo de cada familia: SAW, SQUARE, PULSE, TRI
t_wv:    .byte "OFF  ",0,0,0," SINE",0,0,0," TRI ",0,0,0,"SQUAR",0,0,0," SAW ",0,0,0,"PULSE",0,0,0," RESO",0,0,0,"METAL",0,0,0
         .byte "WHITE",0,0,0,"METAL",0,0,0," CHIP",0,0,0," TONE",0,0,0
t_dsyn:  .byte "DRUM SYNTH  ",0
NFX = 8
; nivel, repeticion, tiempo, filtro
fxp:     .byte 0,0,1,0, 6,7,1,1, 8,12,5,2, 7,11,2,3, 7,13,1,3, 9,2,6,0, 6,9,6,0, 10,14,6,2
t_fxn:   .byte "DRY    ",0,"ROOM   ",0,"HALL   ",0,"PLATE  ",0,"SPRING ",0,"SLAP   ",0,"ECHO   ",0,"DUB    ",0,"CUSTOM ",0
