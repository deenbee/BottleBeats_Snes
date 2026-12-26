; ============================================================
;  Pestanas TRK, INS, MIX, SONG y DEMO
; ============================================================

; mueve A segun la cruceta: +1 / -1 con las mascaras v0 / v1, entre 0 y v2 dando la vuelta
wrap:
  sta t0
  lda new
  and v0
  beq @d
  lda t0
  inc a
  cmp v2
  bcc @s
  lda #0
@s:
  sta t0
@d:
  lda new
  and v1
  beq @x
  lda t0
  bne @m
  lda v2
@m:
  dec a
  sta t0
@x:
  lda t0
  rts

; igual, pero para en 0 y en v2
clamp:
  sta t0
  lda new
  and #J_R
  beq @d
  lda t0
  cmp v2
  bcs @d
  inc t0
@d:
  lda new
  and #J_L
  beq @x
  lda t0
  beq @x
  dec t0
@x:
  lda t0
  rts

updown:                    ; mascaras para una lista vertical
  lda #J_D
  sta v0
  lda #J_U
  sta v1
  rts

say:                       ; mensaje A durante dos segundos
  sta msgn
  lda #120
  sta msg
  inc dirty
  rts

; Y + ...: A copia, X pega, arriba / abajo instrumento
in_y:
  lda newl
  and #K_A
  beq @np
  jsr view_pat
  ldy #0
  tyx
@c:
  lda [pp],y
  sta CLIP,x
  inx
  iny
  cpy #176
  bne @c
  lda #'C'
  sta CLIP+176
  lda #2
  jmp say
@np:
  lda newl
  and #K_X
  beq @ni
  lda CLIP+176
  cmp #'C'
  bne @no
  jsr view_pat
  ldy #0
  tyx
@p:
  lda CLIP,x
  sta [pp],y
  inx
  iny
  cpy #176
  bne @p
  jsr resend
  lda #3
  jmp say
@no:
  lda #4
  jmp say
@ni:
  jmp in_inst

; ------------------------------------------------------------ TRK
in_trk:
  jsr pat_lr
  lda pad
  and #J_B
  beq @nb
  lda tfld
  bne @n0
  jmp in_note
@n0:
  cmp #1
  bne @n1
  jmp in_inst
@n1:
  jmp trk_fx
@nb:
  lda pad
  and #J_Y
  beq @ny
  jmp in_y
@ny:
  lda new
  and #J_U+J_D+J_L+J_R
  beq @nm
  inc dirty
  jsr updown
  lda #16
  sta v2
  lda curx
  jsr wrap
  sta curx
  lda #J_R                 ; 3 pistas x 4 campos
  sta v0
  lda #J_L
  sta v1
  lda #12
  sta v2
  lda cury
  sec
  sbc #8
  asl a
  asl a
  ora tfld
  jsr wrap
  pha
  and #3
  sta tfld
  pla
  lsr a
  lsr a
  clc
  adc #8
  sta cury
@nm:
  lda tfld
  cmp #2
  bcc @ax
  lda newl
  and #K_A
  beq @ax
  inc dirty                ; A sobre el efecto: lo borra
  jsr view_pat
  jsr cell_y
  jsr inst_y
  lda [pp],y
  and #7
  sta [pp],y
  jsr inst_y
  lda #0
  sta [pp],y
  jmp resend
@ax:
  jmp in_ax

trk_fx:
  lda new
  and #J_U+J_D+J_L+J_R
  bne @go
  rts
@go:
  inc dirty
  jsr view_pat
  jsr cell_y
  jsr inst_y
  lda tfld
  cmp #2
  bne @par
  lda #J_U
  sta v0
  lda #J_D
  sta v1
  lda #9
  sta v2
  lda [pp],y
  lsr a
  lsr a
  lsr a
  lsr a
  jsr wrap
  asl a
  asl a
  asl a
  asl a
  sta t1
  lda [pp],y
  and #7
  ora t1
  sta [pp],y
  jmp resend
@par:
  jsr inst_y
  lda [pp],y
  sta t1
  lda new
  and #J_U
  beq @a
  inc t1
@a:
  lda new
  and #J_D
  beq @b
  dec t1
@b:
  lda new
  and #J_R
  beq @c
  lda t1
  clc
  adc #16
  sta t1
@c:
  lda new
  and #J_L
  beq @d
  lda t1
  sec
  sbc #16
  sta t1
@d:
  lda t1
  sta [pp],y
  jmp resend

row_ptr:                   ; X = renglon A, columna 1
  rep #$20
  and #$FF
  asl a
  asl a
  asl a
  asl a
  asl a
  asl a
  inc a
  inc a
  tax
  sep #$20
  rts

trk_row:                   ; A = paso -> renglon (un hueco cada negra)
  sta t0
  lsr a
  lsr a
  clc
  adc t0
  adc #6
  rts

draw_trk:
  jsr view_pat
  lda stage
  cmp #1
  bne @nh
  lda #4                   ; titulos
  jsr row_ptr
  rep #$20
  txa
  clc
  adc #6
  tax
  sep #$20
  stz trk
  ldy #t_names+40
@h:
  lda trk
  jsr bitof_keep
  and f:S_MUTEM
  beq @hw
  lda #GRAY
  bra @hc
@hw:
  lda #BLUE
@hc:
  sta col
  jsr puts
  iny
  jsr skip5
  inc trk
  lda trk
  cmp #3
  bne @h
@nh:
  lda #4
  sec
  sbc stage
  asl a
  asl a
  sta t3
  clc
  adc #4
  sta t3+1
@row:
  lda t3
  jsr trk_row
  jsr row_ptr
  lda #GRAY
  sta col
  lda t3
  and #3
  bne @nw
  lda #WHITE
  sta col
@nw:
  lda t3
  inc a
  jsr put2
  inx
  inx
  phx                      ; fuera del largo del patron: gris
  jsr shown
  rep #$20
  and #$FF
  tax
  sep #$20
  lda t3
  cmp f:S_PLEN,x
  lda #0
  adc #0
  sta v1
  stz trk
  plx
@cell:
  phx
  lda trk
  rep #$20
  and #$FF
  tax
  sep #$20
  lda a:tofs,x
  clc
  adc t3
  rep #$20
  and #$FF
  tay
  sep #$20
  plx
  lda #WHITE
  jsr dimcol
  lda [pp],y
  sta v0
  beq @none
  cmp #1
  beq @off
  jsr putnote
  bra @ins
@off:
  lda #RED
  jsr dimcol
  phy
  ldy #t_off
  jsr puts
  ply
  bra @ins
@none:
  jsr dashes
@ins:
  inx
  inx
  jsr inst_y
  lda v0
  cmp #2
  bcc @noi
  lda #YELLOW
  jsr dimcol
  lda [pp],y
  and #7
  ora #$30
  bra @pi
@noi:
  lda #GRAY
  sta col
  lda #'-'
@pi:
  jsr putc
  lda [pp],y
  lsr a
  lsr a
  lsr a
  lsr a
  beq @nofx
  phx
  rep #$20
  and #15
  tax
  sep #$20
  lda a:t_fx,x
  plx
  pha
  lda #BLUE
  jsr dimcol
  pla
  jsr putc
  jsr inst_y
  lda [pp],y
  jsr puthex
  bra @next
@nofx:
  jsr dashes
@next:
  inx
  inx
  inc trk
  lda trk
  cmp #3
  beq @end
  jmp @cell
@end:
  inc t3
  lda t3
  cmp t3+1
  beq @x
  jmp @row
@x:
  rts

dimcol:                    ; color A, o gris si v1
  pha
  lda v1
  beq @n
  pla
  lda #GRAY
  sta col
  rts
@n:
  pla
  sta col
  rts
dashes:
  lda #GRAY
  sta col
  lda #'-'
  jsr putc
  lda #'-'
  jsr putc
  lda #'-'
  jmp putc
skip5:
  rep #$20
  txa
  clc
  adc #10
  tax
  sep #$20
  rts
bitof_keep:                ; como bitof, conserva X
  phx
  jsr bitof
  plx
  rts

; ------------------------------------------------------------ INS
; A = parametro -> X = posicion en la cancion, v0 corrimiento, v1 maximo, v2 invertido
ins_at:
  asl a
  asl a
  rep #$20
  and #$FF
  tax
  sep #$20
  lda a:ins_tab+1,x
  sta v0
  lda a:ins_tab+2,x
  sta v1
  lda a:ins_tab+3,x
  sta v2
  lda a:ins_tab,x
  sta t0
  lda cins
  asl a
  asl a
  asl a
  ora t0
  sta t0
  lda f:S_KIT
  cmp #2
  bne @pc
  lda t0
  ora #64
  sta t0
@pc:
  lda t0
  rep #$20
  and #$FF
  tax
  stx pofs
  sep #$20
  rts

ins_get:                   ; A = parametro -> A = valor a mostrar
  jsr ins_at
  phy
  lda f:S_INST,x
  pha
  lda v0
  rep #$20
  and #$FF
  tay
  sep #$20
  pla
@l:
  cpy #0
  beq @s
  lsr a
  dey
  bra @l
@s:
  ply
  and v1
  bra ins_inv
ins_inv:
  sta t0
  lda v2
  beq @n
  lda v1
  sec
  sbc t0
  rts
@n:
  lda t0
  rts

ins_set:                   ; A = valor, tras ins_at / ins_get
  jsr ins_inv
  sta t0
  lda v1
  sta t0+1
  lda v0
  rep #$20
  and #$FF
  tay
  sep #$20
@l:
  cpy #0
  beq @s
  asl t0
  asl t0+1
  dey
  bra @l
@s:
  ldx pofs
  lda t0+1
  eor #$FF
  and f:S_INST,x
  ora t0
  sta f:S_INST,x
  jmp send_par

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
  and #7
  sta cins
  inc dirty
@nr:
  lda new
  and #J_U+J_D
  beq @nv
  jsr updown
  lda #10
  sta v2
  lda cpar
  jsr wrap
  sta cpar
@nv:
  lda new
  and #J_L+J_R
  beq @nh
  inc dirty
  lda cpar
  jsr ins_get
  sta t1
  lda new
  and #J_R
  beq @dn
  lda t1
  cmp v1
  bcs @nh
  inc a
  bra @st
@dn:
  lda t1
  beq @nh
  dec a
@st:
  jsr ins_set
@nh:
  lda newl
  and #K_A
  beq @x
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

draw_ins:
  lda stage
  cmp #2
  bne @low
  lda #4
  jsr row_ptr
  lda #WHITE
  sta col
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
  bra @go
@low:
  lda #5
@go:
  sta t3
  clc
  adc #5
  sta t3+1
@p:
  lda t3
  asl a
  adc #6
  jsr row_ptr
  lda t3
  rep #$20
  and #$FF
  phx
  tax
  sep #$20
  lda a:par_col,x
  plx
  sta col
  lda t3
  asl a
  asl a
  asl a
  rep #$20
  and #$FF
  clc
  adc #t_par
  tay
  sep #$20
  jsr puts
  inx
  inx
  phx
  lda t3
  jsr ins_get
  plx
  sta t1
  lda #YELLOW
  sta col
  lda t3
  bne @num
  lda t1                   ; la onda por su nombre
  asl a
  asl a
  asl a
  rep #$20
  and #$FF
  clc
  adc #t_wave
  tay
  sep #$20
  jsr puts
  bra @next
@num:
  lda t1
  jsr put2
  inx
  inx
  lda v1                   ; barra de 16
  cmp #31
  bne @n31
  lsr t1
  bra @bar
@n31:
  cmp #7
  bne @bar
  asl t1
  inc t1
@bar:
  ldy #0
@bl:
  lda #GREEN
  sta col
  tya
  cmp t1
  beq @on
  bcs @off
@on:
  lda t1
  beq @off
  lda #(BAR+32)&255
  bra @w
@off:
  lda #GRAY
  sta col
  lda #(BAR+33)&255
@w:
  jsr putc
  iny
  cpy #16
  bne @bl
@next:
  inc t3
  lda t3
  cmp t3+1
  beq @x
  jmp @p
@x:
  rts

; ------------------------------------------------------------ MIX
mix_x:                     ; X = lugar del valor del renglon en S_PARM
  lda cmix
  cmp #11
  bcc @t
  adc #21                  ; 11-13 -> 33-35
@t:
  rep #$20
  and #$FF
  tax
  sep #$20
  rts
mix_send:                  ; manda S_PARM + X
  rep #$20
  txa
  clc
  adc #128
  tax
  sep #$20
  inc dirty
  jmp send_par

in_mix:
  lda new
  and #J_U+J_D
  beq @nv
  jsr updown
  lda #14
  sta v2
  lda cmix
  jsr wrap
  sta cmix
@nv:
  lda new
  and #J_L+J_R
  beq @nh
  jsr mix_x
  lda #15
  sta v2
  lda cmix
  cmp #13
  bne @c
  lda #6
  sta v2
@c:
  lda f:S_PARM,x
  jsr clamp
  bne @ok
  pha
  lda cmix
  cmp #13                  ; el tiempo del eco no baja de 1
  bne @p
  pla
  lda #1
  bra @ok
@p:
  pla
@ok:
  sta f:S_PARM,x
  jsr mix_send
@nh:
  lda cmix
  cmp #11
  bcc @trk
  rts
@trk:
  lda newl
  and #K_L+K_R
  beq @np
  jsr mix_x
  lda newl
  and #K_R
  beq @pl
  lda f:S_PARM+11,x
  cmp #16
  bcs @np
  inc a
  bra @ps
@pl:
  lda f:S_PARM+11,x
  beq @np
  dec a
@ps:
  sta f:S_PARM+11,x
  rep #$20
  txa
  clc
  adc #11
  tax
  sep #$20
  jsr mix_send
@np:
  lda newl
  and #K_X
  beq @ne
  jsr mix_x
  lda f:S_PARM+22,x
  eor #1
  sta f:S_PARM+22,x
  rep #$20
  txa
  clc
  adc #22
  tax
  sep #$20
  jsr mix_send
@ne:
  lda newl
  and #K_A
  beq @nm
  inc dirty
  lda cmix
  jmp mute
@nm:
  lda new
  and #J_Y
  bne solo
  rts

solo:                      ; calla las demas; otra vez, vuelven todas
  inc dirty
  lda #$FF
  sta t1
  lda #7
  sta t1+1
  lda cmix
  cmp #8
  bcs @m
  jsr bitof
  eor #$FF
  sta t1
  bra @go
@m:
  sbc #8
  jsr bitof
  eor #7
  sta t1+1
@go:
  lda f:S_MUTE
  cmp t1
  bne @set
  lda f:S_MUTEM
  cmp t1+1
  bne @set
  stz t1
  stz t1+1
@set:
  lda t1
  sta f:S_MUTE
  lda t1+1
  sta f:S_MUTEM
  jmp resend

is_muted:                  ; pista A -> A distinto de 0
  phx
  cmp #8
  bcs @m
  jsr bitof
  and f:S_MUTE
  bra @x
@m:
  sbc #8
  jsr bitof
  and f:S_MUTEM
@x:
  plx
  cmp #0
  rts

draw_mix:
  lda #4
  jsr row_ptr
  lda #GRAY
  sta col
  ldy #t_mixh
  jsr puts
  stz t3
@t:
  lda t3
  clc
  adc #6
  jsr row_ptr
  lda t3
  jsr is_muted
  jsr lane_color
  lda t3                   ; nombre: 5 bytes cada uno
  asl a
  asl a
  adc t3
  rep #$20
  and #$FF
  clc
  adc #t_names
  tay
  sep #$20
  jsr puts
  lda col                  ; los valores en blanco
  cmp #GRAY
  beq @mu
  lda #WHITE
  sta col
@mu:
  inx
  inx
  phx
  lda t3
  rep #$20
  and #$FF
  tax
  sep #$20
  lda f:S_PARM,x
  sta v0
  lda f:S_PARM+11,x
  sta v1
  lda f:S_PARM+22,x
  sta v2
  plx
  lda v0
  jsr put2
  inx
  inx
  inx
  inx
  lda v1                   ; paneo: L8 ... C ... R8
  sec
  sbc #8
  beq @cen
  bcs @r
  eor #$FF
  inc a
  pha
  lda #'L'
  bra @lr
@r:
  pha
  lda #'R'
@lr:
  jsr putc
  pla
  ora #$30
  jsr putc
  bra @e
@cen:
  lda #'C'
  jsr putc
  lda #' '
  jsr putc
@e:
  inx
  inx
  inx
  inx
  ldy #t_on
  lda v2
  bne @eo
  lda #GRAY
  sta col
  ldy #t_no
@eo:
  jsr puts
  inc t3
  lda t3
  cmp #11
  beq @echo
  jmp @t
@echo:
  stz t3
@el:
  lda t3
  clc
  adc #19
  jsr row_ptr
  lda #BLUE
  sta col
  lda t3
  asl a
  asl a
  asl a
  asl a
  rep #$20
  and #$FF
  clc
  adc #t_echo
  tay
  sep #$20
  jsr puts
  phx
  lda t3
  rep #$20
  and #$FF
  tax
  sep #$20
  lda f:S_PARM+33,x
  plx
  sta t1
  jsr put2
  inx
  inx
  ldy #0
@bl:
  lda #GREEN
  sta col
  tya
  cmp t1
  lda #(BAR+32)&255
  bcc @w
  lda #GRAY
  sta col
  lda #(BAR+33)&255
@w:
  jsr putc
  iny
  cpy #15
  bne @bl
  inc t3
  lda t3
  cmp #3
  bne @el
  rts

vu_read:                   ; el motor va mostrando pista x 16 + nivel
  lda $2142
  cmp $2142
  bne @x
  pha
  lsr a
  lsr a
  lsr a
  lsr a
  cmp #11
  bcs @p
  rep #$20
  and #15
  tax
  sep #$20
  pla
  and #15
  cmp vu,x
  bcc @x
  sta vu,x
@x:
  rts
@p:
  pla
  rts

meters:
  lda tab
  cmp #3
  beq @go
  rts
@go:
  ldx #0
@t:
  lda vu,x                 ; el pico queda y baja despacio
  cmp vup,x
  bcs @pk
  lda frame
  and #7
  bne @np
  lda vup,x
  beq @np
  dec a
@pk:
  sta vup,x
@np:
  lda vu,x
  sec
  sbc #3
  bcs @l
  lda #0
@l:
  sta v0                   ; barras encendidas
  lda vup,x
  sec
  sbc #4
  sta v1
  lda vu,x
  beq @z
  lda frame
  and #1
  beq @z
  dec vu,x
@z:
  phx
  rep #$20
  txa
  clc
  adc #6
  asl a
  asl a
  asl a
  asl a
  asl a
  asl a
  adc #36
  tax
  sep #$20
  ldy #0
@b:
  lda mcol,y
  sta col
  tya
  cmp v0
  bcc @on
  cmp v1
  beq @peak
  lda #GRAY
  sta MAP+1,x
  lda #BAR+1
  bra @w
@peak:
  lda #WHITE
  sta col
@on:
  lda col
  sta MAP+1,x
  lda #BAR
@w:
  sta MAP,x
  inx
  inx
  iny
  cpy #12
  bne @b
  plx
  inx
  cpx #11
  bne @t
  rts

; ------------------------------------------------------------ SONG
song_at:                   ; A = posicion del cursor
  lda sy
  sec
  sbc #4
  asl a
  asl a
  asl a
  ora sx
  rts
start_pos:
  lda tab
  cmp #4
  bne @z
  lda sy
  cmp #4
  bcs song_at
@z:
  lda #0
  rts
song_x:                    ; X = posicion del cursor
  jsr song_at
  rep #$20
  and #$FF
  tax
  sep #$20
  rts

in_song:
  jsr pat_lr
  lda sy
  cmp #4
  bcc @par
  jmp in_order
@par:
  lda new
  and #J_L+J_R
  beq @nv
  inc dirty
  lda sy
  bne @p1
  lda #210                 ; tempo 40-250
  sta v2
  lda f:S_BPM
  sec
  sbc #40
  jsr clamp
  clc
  adc #40
  sta f:S_BPM
  jmp resend
@p1:
  cmp #1
  bne @p2
  lda #7
  sta v2
  lda f:S_SWING
  jsr clamp
  sta f:S_SWING
  jmp resend
@p2:
  cmp #2
  bne @p3
  lda #15
  sta v2
  jsr shown
  rep #$20
  and #$FF
  tax
  sep #$20
  lda f:S_PLEN,x
  dec a
  jsr clamp
  inc a
  sta f:S_PLEN,x
  rts
@p3:
  lda #127
  sta v2
  lda f:S_LEN
  dec a
  jsr clamp
  inc a
  sta f:S_LEN
  rts
@nv:
  lda new
  and #J_U
  beq @d
  lda sy
  beq @d
  dec sy
@d:
  lda new
  and #J_D
  beq @x
  inc sy
@x:
  rts

in_order:
  lda pad
  and #J_B
  beq @mv
  lda new
  and #J_U+J_D+J_L+J_R
  beq @x
  inc dirty
  jsr song_x
  lda f:S_ORDER,x
  sta t1
  lda new
  and #J_U
  beq @a
  inc t1
@a:
  lda new
  and #J_D
  beq @b
  dec t1
@b:
  lda new
  and #J_R
  beq @c
  lda t1
  clc
  adc #8
  sta t1
@c:
  lda new
  and #J_L
  beq @e
  lda t1
  sec
  sbc #8
  sta t1
@e:
  lda t1
  and #31
  sta f:S_ORDER,x
@x:
  rts
@mv:
  lda new
  and #J_U
  beq @d
  dec sy
@d:
  lda new
  and #J_D
  beq @l
  jsr song_at              ; si abajo todavia hay cancion
  clc
  adc #8
  cmp f:S_LEN
  bcs @l
  inc sy
@l:
  lda new
  and #J_L
  beq @r
  lda sx
  beq @r
  dec sx
@r:
  lda new
  and #J_R
  beq @i
  lda sx
  cmp #7
  bcs @i
  inc sx
@i:
  lda sy                   ; volvio a los valores de arriba
  cmp #4
  bcc @x
  lda newl
  and #K_A
  beq @del
  lda f:S_LEN              ; inserta una copia
  cmp #128
  bcs @x
  inc dirty
  inc a
  sta f:S_LEN
  jsr song_x
  stx t2
  ldx #126
@s:
  lda f:S_ORDER,x
  sta f:S_ORDER+1,x
  dex
  bmi @lim
  cpx t2
  bcs @s
@del:
  lda newl
  and #K_X
  beq @lim
  lda f:S_LEN
  cmp #2
  bcc @lim
  inc dirty
  dec a
  sta f:S_LEN
  jsr song_x
@q:
  cpx #127
  bcs @lim
  lda f:S_ORDER+1,x
  sta f:S_ORDER,x
  inx
  bra @q
@lim:                      ; el cursor no pasa del final
  jsr song_at
  cmp f:S_LEN
  bcc @y
  lda f:S_LEN
  dec a
  pha
  and #7
  sta sx
  pla
  lsr a
  lsr a
  lsr a
  clc
  adc #4
  sta sy
@y:
  rts

draw_song:
  lda stage
  cmp #3
  beq @par
  jmp draw_order
@par:
  lda #GRAY
  sta col
  lda #4
  ldy #t_tempo
  jsr @lab
  lda f:S_BPM
  jsr putdec
  lda #5
  ldy #t_swing
  jsr @lab
  lda f:S_SWING
  jsr putdec
  lda #6
  ldy #t_plen
  jsr @lab
  phx
  jsr shown
  rep #$20
  and #$FF
  tax
  sep #$20
  lda f:S_PLEN,x
  plx
  jsr putdec
  inx
  inx
  jsr shown
  jsr putpat
  lda #7
  ldy #t_slen
  jsr @lab
  lda f:S_LEN
  jmp putdec
@lab:
  jsr row_ptr
  lda #WHITE
  sta col
  jsr puts
  lda #YELLOW
  sta col
  rts

draw_order:                ; 64 posiciones por vuelta
  lda stage
  cmp #2
  beq @first
  lda #64
  bra @go
@first:
  lda #0
@go:
  sta t3
  clc
  adc #64
  sta t3+1
@row:
  lda t3
  lsr a
  lsr a
  lsr a
  clc
  adc #9
  jsr row_ptr
  lda #GRAY
  sta col
  lda t3
  inc a
  jsr putdec
  inx
  inx
@e:
  lda t3
  cmp f:S_LEN
  bcs @empty
  lda #WHITE
  sta col
  lda play
  beq @c
  lda smode
  beq @c
  lda t3
  cmp vpos
  bne @c
  lda #GREEN
  sta col
@c:
  phx
  lda t3
  rep #$20
  and #$FF
  tax
  sep #$20
  lda f:S_ORDER,x
  plx
  jsr putpat
  bra @n
@empty:
  lda #GRAY
  sta col
  lda #'.'
  jsr putc
  lda #'.'
  jsr putc
@n:
  inx
  inx
  inc t3
  lda t3
  and #7
  bne @e
  lda t3
  cmp t3+1
  bne @row
  rts

; ------------------------------------------------------------ DEMO
loaded:
  stz sx
  stz sy
  stz epat
  lda #1
  sta smode
  jsr send_song
  lda #0
  jmp say

in_demo:
  lda new
  and #J_U+J_D
  beq @nv
  jsr updown
  lda #13
  sta v2
  lda cdemo
  jsr wrap
  sta cdemo
  stz conf
@nv:
  lda newl
  and #K_A
  bne @a
  rts
@a:
  lda msg                  ; la segunda A tiene que llegar con el aviso a la vista
  beq @first
  lda conf
  dec a
  cmp cdemo
  beq @do
@first:
  lda cdemo
  inc a
  sta conf
  lda #1
  jmp say
@do:
  stz conf
  lda cdemo
  cmp #9
  bcs @slot
  jsr stop
  lda cdemo
  jsr load_demo
  jmp loaded
@slot:
  jsr slot_x               ; 9 y 11 guardan, 10 y 12 cargan
  lda cdemo
  and #1
  beq @load
  txy
  ldx #0
  jsr copy_song
  lda #5
  jmp say
@load:
  jsr slot_ok
  beq @ok
  lda #4
  jmp say
@ok:
  phx
  jsr stop
  plx
  ldy #0
  jsr copy_song
  jmp loaded

slot_x:                    ; X = lugar de la cancion guardada del renglon
  ldx #SONGLEN
  lda cdemo
  cmp #11
  bcc @x
  ldx #SONGLEN*2
@x:
  rts
slot_ok:                   ; Z si hay una cancion en X
  lda f:SONG,x
  cmp #'B'
  bne @x
  lda f:SONG+1,x
  cmp #'B'
  bne @x
  lda f:SONG+2,x
  cmp #'S'
  bne @x
  lda f:SONG+3,x
  cmp #'2'
@x:
  rts
copy_song:                 ; de X a Y, dentro de la RAM con bateria
  phb
  rep #$20
  lda #SONGLEN-1
  mvn $70,$70
  sep #$20
  plb
  rts

demo_row:
  cmp #9
  bcc @a
  adc #1
@a:
  clc
  adc #5
  rts

draw_demo:
  stz t3
  ldy #t_demos
@l:
  lda t3
  jsr demo_row
  phy
  jsr row_ptr
  ply
  lda #WHITE
  sta col
  jsr puts
  iny
  inc t3
  lda t3
  cmp #9
  bne @c
  ldy #t_slots
@c:
  cmp #13
  bne @l
  ldx #SONGLEN             ; nombres de lo guardado
  lda #16
  jsr @name
  ldx #SONGLEN*2
  lda #18
  jsr @name
  lda #GRAY
  sta col
  stz t3
  ldy #t_keys
@k:
  lda t3
  clc
  adc #21
  phy
  jsr row_ptr
  ply
  jsr puts
  iny
  inc t3
  lda t3
  cmp #4
  bne @k
  rts
@name:
  sta t3
  jsr slot_ok
  bne @no
  phx
  lda t3
  jsr row_ptr
  rep #$20
  txa
  clc
  adc #36
  tax
  sep #$20
  lda #YELLOW
  sta col
  ply
  lda #8
  sta t1
@n:
  phx
  tyx
  lda f:S_NAME,x
  plx
  and #$7F
  cmp #32
  bcs @g
  lda #32
@g:
  jsr putc
  iny
  dec t1
  bne @n
@no:
  rts

; ------------------------------------------------------------
;  Cursor de las pestanas de texto: bloques azules detras de las letras
hilite:
  lda tab
  cmp #1
  bne @n1
  lda curx
  jsr trk_row
  sta v0
  lda cury
  sec
  sbc #8
  sta t0
  asl a
  asl a
  asl a
  adc t0
  adc #4
  sta v1
  lda tfld
  rep #$20
  and #3
  tax
  sep #$20
  lda v1
  clc
  adc a:fld_x,x
  sta v1
  lda a:fld_w,x
  bra @go
@n1:
  cmp #2
  bne @n2
  lda cpar
  asl a
  clc
  adc #6
  sta v0
  lda #1
  sta v1
  lda #7
  bra @go
@n2:
  cmp #3
  bne @n3
  lda #1
  sta v1
  lda cmix
  cmp #11
  bcs @ec
  adc #6
  sta v0
  lda #4
  bra @go
@ec:
  adc #7
  sta v0
  lda #11
  bra @go
@n3:
  cmp #4
  bne @n4
  lda sy
  cmp #4
  bcs @grid
  adc #4
  sta v0
  lda #1
  sta v1
  lda #14
  bra @go
@grid:
  adc #4
  sta v0
  lda sx
  asl a
  adc sx
  adc #5
  sta v1
  lda #2
  bra @go
@n4:
  cmp #6
  bne @n5
  lda cgame
  asl a
  asl a
  clc
  adc cgame
  adc #5
  sta v0
  lda #3
  sta v1
  lda #14
  bra @go
@n5:
  lda cdemo
  jsr demo_row
  sta v0
  lda #1
  sta v1
  lda #14
@go:                       ; A bloques desde la columna v1, renglon v0
  sta v2
  lda v1
  asl a
  asl a
  asl a
  sta t0
  lda v0
  asl a
  asl a
  asl a
  sta t0+1
  lda #6
  sta t1
  lda #$12
  sta t1+1
@b:
  jsr spr
  lda t0
  clc
  adc #8
  sta t0
  dec v2
  bne @b
  ; --- renglon que suena en TRK
  lda tab
  cmp #1
  bne @off
  lda play
  bne @on
@off:
  jmp htab_off
@on:
  lda vstep
  jsr trk_row
  asl a
  asl a
  sta HTAB                 ; dos tramos iguales hasta el renglon
  sta HTAB+3
  lda #$FF
  sta HTAB+1
  sta HTAB+4
  sta HTAB+8
  sta HTAB+10
  stz HTAB+2
  stz HTAB+5
  lda #8
  sta HTAB+6
  stz HTAB+7
  lda #1
  sta HTAB+9
  stz HTAB+11
  stz HTAB+12
  rts

; ------------------------------------------------------------
mcol:    .byte GREEN,GREEN,GREEN,GREEN,GREEN,GREEN,GREEN,GREEN,YELLOW,YELLOW,RED,RED
fld_x:   .byte 0,4,5,6
fld_w:   .byte 3,1,1,2
; lugar, corrimiento, maximo, invertido (en el chip, mas alto es mas rapido)
ins_tab: .byte 0,0,3,0, 1,0,7,0, 1,4,7,0, 2,0,15,0, 3,0,15,1, 3,4,7,1, 4,5,7,0, 4,0,31,1, 5,2,31,0, 7,4,15,0
; un tono por grupo: timbre, envolvente, salida
par_col: .byte BLUE,BLUE,BLUE,BLUE,WHITE,WHITE,WHITE,WHITE,RED,RED
t_par:   .byte "WAVE   ",0,"TONE   ",0,"TONE TO",0,"GLIDE  ",0,"ATTACK ",0,"DECAY  ",0,"SUSTAIN",0,"FADE   ",0,"VOLUME ",0,"VIBRATO",0
t_wave:  .byte "SAW    ",0,"SQUARE ",0,"PULSE  ",0,"TRI+SIN",0
t_ins:   .byte "INSTRUMENT ",0
t_bpc:   .byte "909+808",0
t_bchip: .byte "CHIP   ",0
t_names: .byte "KICK",0,"SNAR",0,"HATC",0,"HATO",0,"CLAP",0,"TOM ",0,"PERC",0,"CRSH",0,"BASS",0,"SYN1",0,"SYN2",0
t_mixh:  .byte "     VOL PAN ECHO",0
t_on:    .byte "ON",0
t_no:    .byte "--",0
t_echo:  .byte "ECHO VOLUME  ",0,0,0,"ECHO REPEAT  ",0,0,0,"ECHO TIME    ",0,0,0
t_off:   .byte "OFF",0
t_tempo: .byte "TEMPO          ",0
t_swing: .byte "SWING          ",0
t_plen:  .byte "PATTERN LENGTH ",0
t_slen:  .byte "SONG LENGTH    ",0
t_slots: .byte "SAVE TO SLOT 1",0,"LOAD SLOT 1",0,"SAVE TO SLOT 2",0,"LOAD SLOT 2",0
t_keys:  .byte "SELECT+PAD   TABS / TEMPO",0,"SELECT       SONG / LOOP",0,"SELECT+LR    KIT",0,"Y+A Y+X      COPY PASTE",0
.include "game.s"
