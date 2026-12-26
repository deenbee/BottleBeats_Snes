; ============================================================
;  Bottle Beats SNES - programa principal (65816)
;  Convencion: todas las rutinas entran y salen con A de 8 bits, X e Y de 16.
; ============================================================
MAP    = $0800             ; copia del mapa de fondo (32 x 28 palabras)
OAM    = $0F00
OAMHI  = $1100
HTAB   = $1120             ; tabla HDMA de la ventana del cabezal

SONG   = $700000           ; la cancion vive en la RAM con bateria
S_BPM  = SONG+4
S_SWING = SONG+5
S_LEN  = SONG+6
S_KIT  = SONG+7
S_NAME = SONG+8
S_MUTE = SONG+16           ; 8 filas de bateria
S_MUTEM = SONG+17          ; bajo y synths
S_PLEN = SONG+32
S_ORDER = SONG+128
S_PARM = SONG+64           ; mixer: 11 volumenes, 11 paneos, 11 ecos y los 3 valores del eco
S_INST = SONG+256          ; 2 bancos x 8 instrumentos x 8 bytes
S_DRUM = SONG+384          ; sinte de percusion: 8 sonidos x 8 bytes, marca, banco y preset de cada fila
S_DMARK = S_DRUM+64
S_DBANK = S_DRUM+65
S_DSND = S_DRUM+66
SONGLEN = $2200            ; detras quedan dos canciones guardadas
CLIP   = $1200             ; patron copiado
PATHI  = $02               ; los patrones empiezan en $70:0200, 256 bytes cada uno

GX     = 48                ; grilla: x inicial, 12 por paso
WHITE  = $20
RED    = $24
GRAY   = $28
GREEN  = $2C
YELLOW = $30
BLUE   = $3C

J_B = $80
J_Y = $40
J_SEL = $20
J_ST = $10
J_U = $08
J_D = $04
J_L = $02
J_R = $01
K_A = $80                  ; byte bajo
K_X = $40
K_L = $20
K_R = $10

.ram
.org $0000
t0:      .res 2
t1:      .res 2
t2:      .res 2
t3:      .res 2
sptr:    .res 3
pp:      .res 3            ; puntero largo al patron
sp3:     .res 3            ; puntero de la carga del audio
frame:   .res 1
ready:   .res 1
pad:     .res 1            ; byte alto y bajo
padl:    .res 1
old:     .res 1
oldl:    .res 1
new:     .res 1
newl:    .res 1
rep:     .res 1
dirty:   .res 1
stage:   .res 1            ; 3 filas 0-5, 2 filas 6-10, 1 titulo y ayuda
col:     .res 1
seltap:  .res 1            ; Select suelto sin combinar
hold:    .res 1
rng:     .res 2
; --- audio ---
ac:      .res 1
a1:      .res 1
a2:      .res 1
aseq:    .res 1
pkt:     .res 14
; --- secuenciador ---
play:    .res 1
smode:   .res 1            ; 0 patron en bucle, 1 cancion
npat:    .res 1            ; paso siguiente (ya enviado)
nstep:   .res 1
npos:    .res 1
vpat:    .res 1            ; paso que esta sonando
vstep:   .res 1
vpos:    .res 1
lastcnt: .res 1
trg:     .res 2            ; filas que sonaron en el paso enviado / actual
led:     .res 11
; --- editor ---
curx:    .res 1
cury:    .res 1
epat:    .res 1            ; patron a la vista
songpos: .res 1
lastn:   .res 3
lasti:   .res 3
oamx:    .res 2
st:      .res 16
msg:     .res 1            ; aviso temporal en la linea de ayuda
msgn:    .res 1
; --- pestanas ---
tab:     .res 1            ; 0 SEQ 1 TRK 2 INS 3 MIX 4 SONG 5 DEMO 6 GAME
tfld:    .res 1            ; TRK: nota, instrumento, efecto, valor
trk:     .res 1
cins:    .res 1            ; INS: instrumento y renglon
cpar:    .res 1
cmix:    .res 1            ; MIX: 0-10 pistas, 11-13 eco
sx:      .res 1            ; SONG
sy:      .res 1
cdemo:   .res 1            ; DEMO
dpage:   .res 1            ; pagina dibujada
splash:  .res 1            ; pantalla de inicio
spb:     .res 1
spt:     .res 2
spp:     .res 2
spi:     .res 2
conf:    .res 1            ; renglon esperando la segunda A
v0:      .res 1
v1:      .res 1
v2:      .res 1
pofs:    .res 2
vu:      .res 11
vup:     .res 11
gmode:   .res 1            ; 0 editor, 1 Bottle Shooter, 2 Bottle Racer
cgame:   .res 1
ma:      .res 2            ; multiplicacion
mb:      .res 2
mr:      .res 2
mp:      .res 3            ; mapa del circuito
zpend:

.code
; ------------------------------------------------------------
start:
  sei
  clc
  xce
  sep #$20
  lda #1                   ; ROM rapida: el programa sigue en el banco $80
  sta f:$00420D
  jml BASE+fast
fast:
  rep #$38
  ldx #$1FFF
  txs
  lda #0
  tcd
  sep #$20
  phk
  plb
  lda #$8F
  sta $2100
  stz $4200
  stz $420B
  stz $420C
  ldx #$0000
@r:
  stz $2101,x              ; registros de video en cero (dos veces por los de 16 bits)
  stz $2101,x
  inx
  cpx #$33
  bne @r
  ldx #$0000               ; RAM baja
@z:
  stz $0000,x
  inx
  cpx #$1F00
  bne @z
  jsr splash_on
  ; --- cancion guardada
  ldx #0
@m:
  lda f:SONG,x
  cmp a:magic,x
  bne @new
  inx
  cpx #4
  bne @m
  bra @have
@new:
  lda f:SONG               ; cancion de la primera version: se conserva y se le suma lo nuevo
  cmp #'B'
  bne @demo
  lda f:SONG+3
  cmp #'1'
  bne @demo
  jsr upgrade
  bra @have
@demo:
  lda #0
  jsr load_demo
@have:
  lda #1
  sta smode
  sta rng
  ldx #$0000
  stx pp
  lda #$70
  sta pp+2
  lda #14
  sta lastn
  lda #26
  sta lastn+1
  lda #26
  sta lastn+2
  lda #1
  sta lasti+1
  lda #2
  sta lasti+2
  jsr apu_boot             ; con la pantalla de inicio a la vista
  jsr apu_setup
  jsr splash_off
  jsr video_init
  jsr oam_clear
  jsr draw
  lda $4210
  lda #$81                 ; NMI y lectura automatica del control
  sta $4200
  cli

main:
  lda #1
  sta ready
@w:
  jsr vu_read
  jsr poll
  lda ready
  bne @w
  jsr pads
  jsr input
  lda gmode
  beq @ed
  jmp gloop
@ed:
  jsr poll
  lda stage                ; redibujar se reparte en tres cuadros
  bne @part
  lda dirty
  beq @nd
  stz dirty
  jsr tab_x
  lda a:tab_n,x
  sta stage
@part:
  jsr draw_part
@nd:
  jsr poll
  jsr meters
  jsr sprites
  jmp main

video_init:                ; tiles, colores y registros del editor, con la pantalla apagada
  lda #$80
  sta $2115
  ldx #$0000
  stx $2116
  ldx #GFX_BG_ADR
  ldy #GFX_BG_LEN
  lda #GFX_BG/65536
  jsr vram
  ldx #$2000
  stx $2116
  ldx #GFX_OB_ADR
  ldy #GFX_OB_LEN
  lda #GFX_OB/65536
  jsr vram
  stz $2121
  ldx #GFX_PAL_ADR
  stx $4302
  lda #GFX_PAL/65536
  sta $4304
  ldx #512
  stx $4305
  stz $4300
  lda #$22
  sta $4301
  lda #1
  sta $420B
  lda #1                   ; modo 1, tiles de 8x8
  sta $2105
  lda #$10                 ; mapa de BG1 en $1000
  sta $2107
  lda #$14                 ; BG2: textura de fondo, mapa en $1400 y tiles en $4000
  sta $2108
  lda #$40
  sta $210B
  ldx #$1400
  stx $2116
  ldx #TX_M_ADR
  ldy #TX_M_LEN
  lda #TX_M/65536
  jsr vram
  ldx #$4000
  stx $2116
  ldx #TX_T_ADR
  ldy #TX_T_LEN
  lda #TX_T/65536
  jsr vram
  ldx #$2400               ; potes y faders, tiles 576 en adelante
  stx $2116
  ldx #CT_T_ADR
  ldy #CT_T_LEN
  lda #CT_T/65536
  jsr vram
  stz $210F
  stz $210F
  lda #$01                 ; sprites de 8 y 16 desde $2000
  sta $2101
  stz $210D
  stz $210D
  lda #$FF                 ; el fondo arranca una linea mas abajo, como los sprites
  sta $210E
  sta $210E
  sta $2110
  sta $2110
  lda #$13
  sta $212C
  stz $212E
  lda #$20                 ; ventana 1 para la mezcla de color: la luz del cabezal
  sta $2125
  lda #$FF                 ; ventana vacia hasta que haya cabezal
  sta $2126
  lda #$10
  sta $2130
  lda #$23
  sta $2131
  lda #$22                 ; suma verde y un poco de todo
  sta $2132
  lda #$4B
  sta $2132
  lda #$82
  sta $2132
  ; HDMA 7: bordes de la ventana
  lda #$01
  sta $4370
  lda #$26
  sta $4371
  ldx #HTAB
  stx $4372
  stz $4374
  jmp htab_off

vram:                      ; A:X origen, Y bytes, a la direccion ya puesta en $2116
  stx $4302
  sta $4304
  sty $4305
  lda #1
  sta $4300
  lda #$18
  sta $4301
  lda #1
  sta $420B
  rts

; ------------------------------------------------------------
nmi:
  jml BASE+nmi2
nmi2:
  rep #$30
  pha
  phx
  phy
  phb
  phk
  plb
  sep #$20
  lda f:$004210
  inc frame
  lda splash
  beq @ed
  jsr splash_nmi
  bra @x
@ed:
  lda ready
  beq @x
  ldx #$0000
  stx $2102
  ldx #OAM
  stx $4302
  stz $4304
  ldx #544
  stx $4305
  stz $4300
  lda #$04
  sta $4301
  lda #1
  sta $420B
  lda gmode
  cmp #2
  bne @text
  jsr race_nmi
  bra @on
@text:
  ldx #$1000
  stx $2116
  ldx #MAP
  ldy #1792
  lda #0
  jsr vram
  lda #$80
  sta $420C
  lda gmode
  beq @on
  stz $420C
  lda g_shake              ; la bomba sacude el fondo
  and #3
  sta $210F
  stz $210F
@on:
  lda #$0F
  sta $2100
  stz ready
@x:
  rep #$30
  plb
  ply
  plx
  pla
  rti
.a8

; ------------------------------------------------------------
;  Control
pads:
  lda $4212
  and #1
  bne pads
  lda pad
  sta old
  lda padl
  sta oldl
  lda $4218
  and #$F0
  sta padl
  lda $4219
  sta pad
  lda old
  eor #$FF
  and pad
  sta new
  lda oldl
  eor #$FF
  and padl
  sta newl
  ; repeticion de la cruceta
  lda pad
  and #J_U+J_D+J_L+J_R
  beq @no
  cmp hold
  bne @no
  inc rep
  lda rep
  cmp #18
  bcc @x
  lda #14
  sta rep
  lda hold
  ora new
  sta new
@x:
  rts
@no:
  sta hold
  stz rep
  rts

input:
  lda msg
  beq @nm
  dec msg
  bne @nm
  inc dirty
@nm:
  lda pad
  and #J_SEL
  beq @nosel
  lda new
  and #J_SEL
  beq @comb
  lda #1
  sta seltap
@comb:
  jmp in_sel
@nosel:
  lda seltap               ; Select solo: cambia entre patron y cancion
  beq @ns
  stz seltap
  jsr stop
  lda smode
  eor #1
  sta smode
  inc dirty
@ns:
  lda new
  and #J_ST
  beq @nst
  jsr toggle
@nst:
  lda tab
  beq in_seq
  asl a
  rep #$20
  and #$FF
  tax
  sep #$20
  jmp (tab_in,x)

in_seq:
  jsr pat_lr
  lda pad
  and #J_B
  beq @nob
  jmp in_note
@nob:
  lda pad
  and #J_Y
  beq @noy
  jmp in_y
@noy:
  lda new
  and #J_U+J_D+J_L+J_R
  beq @nd
  jsr cursor
@nd:
in_ax:
  lda newl
  and #K_A
  beq @na
  jsr put_step
@na:
  lda newl
  and #K_X
  beq @nx
  jsr put_acc
@nx:
  rts

pat_lr:
  lda newl
  and #K_L
  beq @nl
  lda epat
  dec a
  and #31
  jsr set_pat
@nl:
  lda newl
  and #K_R
  beq @nr
  lda epat
  inc a
  and #31
  jsr set_pat
@nr:
  rts

set_pat:                   ; patron a la vista; en bucle entra al terminar el actual
  sta epat
  inc dirty
  lda play
  beq @x
  lda smode
  bne @x
  jsr resend
@x:
  rts

cursor:
  inc dirty
  lda new
  and #J_L
  beq @l
  lda curx
  dec a
  and #15
  sta curx
@l:
  lda new
  and #J_R
  beq @r
  lda curx
  inc a
  and #15
  sta curx
@r:
  lda new
  and #J_U
  beq @u
  dec cury
  bpl @u
  lda #10
  sta cury
@u:
  lda new
  and #J_D
  beq @d
  inc cury
  lda cury
  cmp #11
  bne @d
  stz cury
@d:
  rts

; Select + ...
in_sel:
  lda new
  and #J_U+J_D
  beq @nb
  stz seltap
  inc dirty
  lda new
  and #J_U
  beq @dn
  lda f:S_BPM
  cmp #250
  bcs @nb
  inc a
  bra @sb
@dn:
  lda f:S_BPM
  cmp #41
  bcc @nb
  dec a
@sb:
  sta f:S_BPM
  jsr resend
@nb:
  lda new
  and #J_L+J_R
  beq @nw
  stz seltap
  lda new
  and #J_R
  beq @wl
  lda tab
  inc a
  cmp #7
  bcc @sw
  lda #0
  bra @sw
@wl:
  lda tab
  dec a
  bpl @sw
  lda #6
@sw:
  jsr set_tab
@nw:
  lda newl
  and #K_L+K_R
  beq @nk
  stz seltap
  inc dirty
  lda newl
  and #K_R
  beq @kl
  lda f:S_KIT
  inc a
  cmp #4
  bcc @sk
  lda #0
  bra @sk
@kl:
  lda f:S_KIT
  dec a
  bpl @sk
  lda #3
@sk:
  sta f:S_KIT
  jsr send_kit
@nk:
  lda newl
  and #K_A                 ; silencio de la fila
  beq @nm
  stz seltap
  lda tab
  cmp #2
  bcs @nm
  inc dirty
  lda cury
  jsr mute
@nm:
  rts

mute:                      ; fila A
  cmp #8
  bcs @m
  jsr bitof
  sta t0
  lda f:S_MUTE
  eor t0
  sta f:S_MUTE
  jmp resend
@m:
  sbc #8
  jsr bitof
  sta t0
  lda f:S_MUTEM
  eor t0
  sta f:S_MUTEM
  jmp resend

bitof:                     ; A = numero de bit -> A = mascara
  rep #$20
  and #7
  tax
  sep #$20
  lda a:bits,x
  rts

; pp = patron a la vista
view_pat:
  jsr shown
pat_ptr:                   ; pp = patron A
  clc
  adc #PATHI
  sta pp+1
  rts
shown:                     ; A = patron que se muestra: el que suena si es una cancion
  lda play
  beq @e
  lda smode
  beq @e
  lda vpat
  rts
@e:
  lda epat
  rts

; Y = desplazamiento de la celda del cursor en la pista melodica (campo de notas)
cell_y:
  lda cury
  sec
  sbc #8
  rep #$20
  and #3
  tax
  sep #$20
  lda a:tofs,x
  clc
  adc curx
  rep #$20
  and #$FF
  tay
  sep #$20
  rts

cur_y:                     ; Y = columna del cursor
  lda curx
  rep #$20
  and #15
  tay
  sep #$20
  rts

put_step:
  inc dirty
  jsr view_pat
  lda cury
  cmp #8
  bcs @mel
  jsr bitof
  sta t0
  jsr cur_y
  lda [pp],y
  eor t0
  sta [pp],y
  and t0
  beq @clr
  lda #0
  jsr hear_drum
  jmp resend
@clr:
  rep #$20                 ; al quitar el paso se va el acento
  tya
  ora #16
  tay
  sep #$20
  lda t0
  eor #$FF
  and [pp],y
  sta [pp],y
  jmp resend
@mel:
  jsr cell_y
  lda [pp],y
  beq @put
  cmp #1
  beq @del
  sta lastn,x
  lda #0
  sta [pp],y
  phy
  jsr inst_y
  lda [pp],y
  and #7
  sta lasti,x
  ply
  jmp resend
@del:
  lda #0
  sta [pp],y
  jmp resend
@put:
  lda lastn,x
  sta [pp],y
  jsr inst_y
  lda lasti,x
  sta [pp],y
  jsr inst_y               ; parametro del efecto
  lda #0
  sta [pp],y
  jsr hear_note
  jmp resend
inst_y:
  rep #$20
  tya
  clc
  adc #16
  tay
  sep #$20
  rts

; X: acento en la bateria, nota OFF en la melodia
put_acc:
  inc dirty
  jsr view_pat
  lda cury
  cmp #8
  bcs @off
  jsr bitof
  sta t0
  jsr cur_y
  lda [pp],y
  ora t0
  sta [pp],y
  rep #$20
  tya
  ora #16
  tay
  sep #$20
  lda [pp],y
  eor t0
  sta [pp],y
  lda t0
  jsr hear_drum
  jmp resend
@off:
  jsr cell_y
  lda [pp],y
  cmp #1
  beq @clr
  lda #1
  bra @s
@clr:
  lda #0
@s:
  sta [pp],y
  jmp resend

; B + cruceta: nota por semitono u octava
in_note:
  lda cury
  cmp #8
  bcc @x
  lda new
  and #J_U+J_D+J_L+J_R
  beq @x
  inc dirty
  jsr view_pat
  jsr cell_y
  lda [pp],y
  cmp #2
  bcs @have
  lda lastn,x
@have:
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
  adc #12
  sta t1
@c:
  lda new
  and #J_L
  beq @d
  lda t1
  sec
  sbc #12
  sta t1
@d:
  lda t1                   ; notas validas: 2 a 61
  cmp #2
  bcc @x
  cmp #62
  bcs @x
  sta lastn,x
  lda [pp],y
  cmp #2
  bcc @h
  lda t1
  sta [pp],y
  jsr resend
  jsr view_pat
  jsr cell_y
@h:
  jsr inst_y
  jsr hear_note
@x:
  rts

; Y + arriba / abajo: instrumento
in_inst:
  lda cury
  cmp #8
  bcc @x
  lda new
  and #J_U+J_D
  beq @x
  inc dirty
  jsr view_pat
  jsr cell_y
  jsr inst_y
  lda new
  and #J_U
  beq @dn
  lda lasti,x
  inc a
  bra @s
@dn:
  lda lasti,x
  dec a
@s:
  and #7
  sta lasti,x
  sta t1
  lda [pp],y               ; conserva el efecto de la celda
  and #$F0
  ora t1
  sta [pp],y
  jsr hear_note
  jmp resend
@x:
  rts

; Pruebas de sonido, solo con el secuenciador parado
hear_drum:                 ; A = mascara de acento
  sta a2
  lda play
  bne @x
  lda t0
  sta a1
  lda #$13
  sta ac
  jsr apu
  lda cury
  rep #$20
  and #$FF
  tax
  sep #$20
  lda #10
  sta led,x
@x:
  rts
hear_note:                 ; X = pista
  lda play
  bne @x
  lda lastn,x
  sta a1
  lda lasti,x
  sta a2
  txa
  clc
  adc #$14
  sta ac
  lda #10
  sta led+8,x
  jsr apu
@x:
  rts

; ------------------------------------------------------------
;  Secuenciador: prepara cada paso y lo manda por adelantado
toggle:
  inc dirty
  lda play
  beq play_go
stop:
  lda play
  beq @x
  stz play
  lda #$12
  sta ac
  jsr apu
  lda smode                ; al parar una cancion queda a la vista el patron que sonaba
  beq @x
  lda vpat
  sta epat
@x:
  rts
play_go:
  stz nstep
  stz npos
  lda epat
  sta npat
  lda smode
  beq @p
  jsr start_pos            ; en SONG, desde la posicion del cursor
  sta npos
  rep #$20
  and #$FF
  tax
  sep #$20
  lda f:S_ORDER,x
  sta npat
@p:
  lda npat
  sta vpat
  stz vstep
  lda npos
  sta vpos
  jsr poll_cnt
  sta lastcnt
  lda #1
  sta play
  jsr send_step
  lda #$11
  sta ac
  jmp apu

poll_cnt:
  lda $2141
  cmp $2141
  bne poll_cnt
  rts

poll:                      ; ya sono el paso enviado?
  lda play
  beq @x
  jsr poll_cnt
  cmp lastcnt
  beq @x
  sta lastcnt
  lda npat
  cmp vpat
  beq @same
  inc dirty
@same:
  sta vpat
  lda nstep
  sta vstep
  lda npos
  cmp vpos
  beq @sp
  inc dirty
@sp:
  sta vpos
  jsr leds
  ; avanzar
  inc nstep
  lda npat
  rep #$20
  and #$FF
  tax
  sep #$20
  lda nstep
  cmp f:S_PLEN,x
  bcc @send
  stz nstep
  lda epat
  sta npat
  lda smode
  beq @send
  lda npos
  inc a
  cmp f:S_LEN
  bcc @np
  lda #0
@np:
  sta npos
  rep #$20
  and #$FF
  tax
  sep #$20
  lda f:S_ORDER,x
  sta npat
@send:
  jmp send_step
@x:
  rts

leds:                      ; luces de las filas que acaban de sonar
  lda trg                  ; los juegos tambien siguen los sonidos
  tsb g_trg
  lda trg+1
  tsb g_trg+1
  ldx #0
@d:
  lsr trg
  bcc @n
  lda #8
  sta led,x
@n:
  inx
  cpx #8
  bne @d
@m:
  lsr trg+1
  bcc @n2
  lda #8
  sta led,x
@n2:
  inx
  cpx #11
  bne @m
  rts

; vuelve a mandar el paso siguiente tras una edicion
resend:
  lda play
  bne @go
  rts
@go:
  jsr poll
  lda smode
  bne @s
  lda nstep
  bne @s
  lda epat
  sta npat
@s:
  lda #$17                 ; que el SPC no lo toque a medio escribir
  sta ac
  jsr apu
  jsr poll_cnt             ; si justo lo toco, el paso ya es otro
  cmp lastcnt
  beq send_step
  jmp poll

send_step:
  lda npat
  jsr pat_ptr
  lda nstep
  rep #$20
  and #15
  tay
  sep #$20
  lda f:S_MUTE
  eor #$FF
  and [pp],y
  sta pkt
  sta trg
  stz trg+1
  jsr inst_y
  lda [pp],y
  sta pkt+1
  jsr inst_y
  ldx #0
@t:
  lda [pp],y               ; nota
  sta t2
  jsr inst_y
  lda [pp],y               ; instrumento y efecto
  sta t2+1
  jsr inst_y
  lda [pp],y
  sta t3
  jsr inst_y
  lda t2+1
  and #$F0
  cmp #$50                 ; P: probabilidad
  bne @np
  jsr random
  and #15
  cmp t3
  bcc @np
  beq @np
  stz t2
@np:
  lda t2+1
  and #$F0
  cmp #$70                 ; N: nota al azar de la pentatonica menor
  bne @nn
  jsr random
  and t3
  phx
  rep #$20
  and #7
  tax
  sep #$20
  lda a:penta,x
  plx
  clc
  adc t2
  sta t2
@nn:
  lda a:bits,x             ; pista en silencio: nota OFF
  and f:S_MUTEM
  beq @nm
  lda #1
  sta t2
@nm:
  lda t2
  cmp #2
  bcc @nl
  lda a:bits,x
  tsb trg+1
@nl:
  phx
  rep #$20
  txa
  sta t0
  asl a
  adc t0
  tax
  sep #$20
  lda t2
  sta pkt+2,x
  lda t2+1
  sta pkt+3,x
  lda t3
  sta pkt+4,x
  plx
  inx
  cpx #3
  bne @t
  ; --- largo del paso, con swing
  lda f:S_BPM
  sec
  sbc #40
  rep #$20
  and #$FF
  asl a
  tax
  lda a:steplen,x
  sta t0
  lsr a
  lsr a
  lsr a
  lsr a
  lsr a
  sta t1
  lda #0
  sta t2
  sep #$20
  lda f:S_SWING
  beq @nsw
  rep #$20
  and #7
  tax
  lda #0
@sw:
  clc
  adc t1
  dex
  bne @sw
  sta t2
  sep #$20
@nsw:
  lda nstep
  lsr a
  rep #$20
  bcs @odd
  lda t0
  adc t2
  bra @ln
@odd:
  lda t0
  sbc t2
@ln:
  sta pkt+11
  sep #$20
  ; --- siete pares de bytes y la confirmacion
  ldx #0
  stz ac
@o:
  lda pkt,x
  sta a1
  lda pkt+1,x
  sta a2
  jsr apu
  inc ac
  inx
  inx
  cpx #14
  bne @o
  lda #$10
  sta ac
  jmp apu

random:                    ; LFSR de 16 bits
  phx
  ldx #5
@l:
  rep #$20
  lda rng
  lsr a
  bcc @n
  eor #$B400
@n:
  sta rng
  sep #$20
  dex
  bne @l
  plx
  lda rng
  rts

; ------------------------------------------------------------
;  Comunicacion con el SPC700
apu:
  lda ac
  sta $2141
  lda a1
  sta $2142
  lda a2
  sta $2143
  inc aseq
  lda aseq
  sta $2140
@w:
  cmp $2140
  bne @w
  rts

send_kit:
  lda f:S_KIT
  sta a1
  lda #$18
  sta ac
  jmp apu

apu_setup:
  stz aseq
@w:
  lda $2143
  cmp #$5A
  bne @w
send_song:                 ; todos los valores de la cancion al motor
  jsr send_kit
  ldx #0
@p:
  jsr send_par
  inx
  cpx #165
  bne @p
  lda f:S_DMARK            ; una cancion sin sinte de percusion recibe el primer banco
  cmp #DRMARK
  beq @d
  lda #0
  jmp dr_bank
@d:
  ldx #128
dr_all:                    ; manda los sonidos del sinte desde X hasta el final
  jsr dr_send
  inx
  cpx #192
  bne dr_all
  rts
; valor X de la cancion (0-127 instrumentos, 128-163 mixer y eco). Conserva X
send_par:
  phx
  stx t0
  lda t0
  sta a1
  cpx #128
  bcs @mix
  and #7
  pha
  lda f:S_INST,x
  sta a2
  pla
  bne @n0
  lda a2                   ; familia de ondas -> primer sample
  asl a
  adc a2
  asl a
  asl a
  asl a
  sta a2
  bra @go
@n0:
  cmp #3
  bne @go
  lda a2                   ; ADSR encendido
  ora #$80
  sta a2
  bra @go
@mix:
  lda f:S_PARM-128,x
  sta a2
@go:
  lda #$19
  sta ac
  jsr apu
  plx
  rts

; valor X (128-191, desde S_INST) del sinte de percusion. Conserva X
dr_send:
  phx
  lda f:S_INST,x
  sta a2
  rep #$20
  txa
  sec
  sbc #128
  sep #$20
  sta a1
  lda #$1A
  sta ac
  jsr apu
  plx
  rts

; Carga el motor y los samples con el protocolo del IPL
apu_boot:
  rep #$20
@r:
  lda $2140
  cmp #$BBAA
  bne @r
  sep #$20
  ldx #0
  lda #$CC
  sta t1
@block:
  rep #$20
  lda a:blocks+5,x         ; largo; 0 = fin
  sta t2
  lda a:blocks+3,x         ; destino
  sta $2142
  sep #$20
  lda a:blocks+0,x
  sta sp3
  lda a:blocks+1,x
  sta sp3+1
  lda a:blocks+2,x
  sta sp3+2
  rep #$20
  lda t2
  sep #$20
  beq @end
  lda #1
  sta $2141
  lda t1
  sta $2140
@a:
  cmp $2140
  bne @a
  ldy #0
@b:
  lda [sp3],y
  sta $2141
  tya
  sta $2140
@c:
  cmp $2140
  bne @c
  iny
  cpy t2
  bne @b
  clc                      ; orden del bloque siguiente: el ultimo indice + 2 o mas, nunca 0
  adc #3
  bne @nz
  lda #3
@nz:
  sta t1
  rep #$20
  txa
  clc
  adc #7
  tax
  sep #$20
  brl @block
@end:
  stz $2141
  lda t1
  sta $2140
@d:
  cmp $2140
  bne @d
  rts

; ------------------------------------------------------------
;  Cancion demo -> RAM con bateria, con el resto de los patrones vacios
load_demo:                 ; A = numero de demo
  sta t0
  asl a
  asl a
  adc t0
  rep #$20
  and #$FF
  tax
  sep #$20
  lda a:demos,x
  sta sp3
  lda a:demos+1,x
  sta sp3+1
  lda a:demos+2,x
  sta sp3+2
  ldy a:demos+3,x
  sty t2
  ldx #0
  ldy #0
@c:
  lda [sp3],y
  sta f:SONG,x
  inx
  iny
  cpy t2
  bne @c
  lda #0
@z:
  sta f:SONG,x
  inx
  cpx #SONGLEN
  bne @z
  stz epat
  rts

upgrade:                   ; mixer e instrumentos de la primera demo, y la marca nueva
  lda a:demos
  sta sp3
  lda a:demos+1
  sta sp3+1
  lda a:demos+2
  sta sp3+2
  ldy #64
@m:
  jsr @c
  cpy #128
  bne @m
  ldy #256
@i:
  jsr @c
  cpy #512
  bne @i
  lda #'2'
  sta f:SONG+3
  rts
@c:
  tyx
  lda [sp3],y
  sta f:SONG,x
  iny
  rts

; ------------------------------------------------------------
;  Dibujo del mapa
; X = destino en MAP; texto en Y terminado en 0; color en col
puts:
  lda $0000,y
  beq @x
  jsr putc
  iny
  bra puts
@x:
  rts
putc:
  sec
  sbc #32
  sta MAP,x
  lda col
  sta MAP+1,x
  inx
  inx
  rts

putdec:                    ; A en 3 cifras
  ldy #$FFFF
  sec
@h:
  iny
  sbc #100
  bcs @h
  adc #100
  pha
  tya
  ora #$30
  jsr putc
  pla
put2:
  ldy #$FFFF
  sec
@t:
  iny
  sbc #10
  bcs @t
  adc #10
  pha
  tya
  ora #$30
  jsr putc
  pla
  ora #$30
  jmp putc

putnote:                   ; nota A (2 o mas) de la pista trk
  phy
  sec
  sbc #2
  ldy #1                   ; el bajo empieza en C1, los synths en C2
  pha
  lda trk
  beq @b
  iny
@b:
  pla
@o:
  cmp #12
  bcc @d
  sbc #12
  iny
  bra @o
@d:
  sty t2
  rep #$20
  and #$FF
  asl a
  clc
  adc #t_notes
  tay
  sep #$20
  lda $0000,y
  jsr putc
  lda $0001,y
  jsr putc
  lda t2
  ora #$30
  jsr putc
  ply
  rts

putpat:                    ; patron A como A1..D8
  pha
  lsr a
  lsr a
  lsr a
  and #3
  clc
  adc #'A'
  jsr putc
  pla
  and #7
  clc
  adc #'1'
  jmp putc

puthex:
  pha
  lsr a
  lsr a
  lsr a
  lsr a
  jsr @d
  pla
  and #15
@d:
  cmp #10
  bcc @n
  adc #6
@n:
  adc #$30
  jmp putc

cls:
  rep #$20
  ldx #0
  lda #0
@c:
  sta MAP,x
  inx
  inx
  cpx #1792
  bne @c
  sep #$20
  rts

draw:
  jsr full
@a:
  jsr draw_part
  lda stage
  bne @a
  rts

full:                      ; borra todo y redibuja la pestana
  jsr cls
  stz dirty
  jsr tab_x
  lda a:tab_n,x
  sta stage
  rts

tab_x:                     ; X = pestana
  lda tab
  rep #$20
  and #$FF
  tax
  sep #$20
  rts

set_tab:
  sta tab
  stz conf
  ldx #21                  ; medidores desde cero
@v:
  stz vu,x
  dex
  bpl @v
  lda tab
  cmp #1                   ; TRK solo muestra las pistas melodicas
  bne @x
  lda cury
  cmp #8
  bcs @x
  lda #8
  sta cury
@x:
  jmp full

draw_part:
  dec stage
  lda stage
  beq head
  jsr tab_x
  rep #$20
  txa
  asl a
  tax
  sep #$20
  jmp (tab_draw,x)

draw_seq:
  jsr view_pat
  stz t3                   ; fila
  lda #6
  sta t3+1
  lda stage
  cmp #2
  beq @row
  lda #6
  sta t3
  lda #11
  sta t3+1
@row:
  jsr states
  jsr row
  inc t3
  lda t3
  cmp t3+1
  bne @row
  rts

head:
  rep #$20
  ldx #0
  lda #0
@z:
  sta MAP+64,x
  sta MAP+128,x
  sta MAP+26*64,x
  inx
  inx
  cpx #64
  bne @z
  sep #$20
  ; --- pestanas
  ldx #1*64
  ldy #t_tabs
  stz t0
@tb:
  lda #GRAY
  sta col
  lda t0
  cmp tab
  bne @tg
  lda #RED
  sta col
@tg:
  jsr puts
  iny
  inx
  inx
  inc t0
  lda t0
  cmp #7
  bne @tb
  ; --- estado
  ldx #2*64+2
  lda #GREEN
  sta col
  ldy #t_play
  lda play
  bne @pl
  lda #GRAY
  sta col
  ldy #t_stop
@pl:
  jsr puts
  lda #WHITE
  sta col
  ldy #t_pat
  lda smode
  beq @sm
  ldy #t_song
@sm:
  jsr puts
  lda smode
  beq @lp
  lda vpos
  ldy play
  jsr song_pos
@lp:
  jsr shown
  jsr putpat
  inx
  inx
  lda f:S_BPM
  jsr putdec
  lda #GRAY
  sta col
  ldy #t_bpm
  jsr puts
  lda #YELLOW
  sta col
  lda f:S_KIT
  asl a
  asl a
  asl a
  rep #$20
  and #$FF
  clc
  adc #t_kits
  tay
  sep #$20
  jsr puts
  lda tab
  bne @nonum
  ; --- numeros de paso
  lda #GRAY
  sta col
  ldx #3*64+12
  ldy #t_nums
  jsr puts
@nonum:
  jsr view_pat
  jmp help

song_pos:                  ; posicion de la cancion + 1
  inc a
  jsr putdec
  inx
  inx
  rts

; X = posicion en el mapa de la fila t3
row_x:
  lda t3
  rep #$20
  and #$FF
  asl a
  asl a
  asl a
  asl a
  asl a
  asl a
  asl a
  clc
  adc #4*64
  tax
  sep #$20
  rts

; estado de las 16 celdas de la fila t3 en st
states:
  lda t3
  cmp #8
  bcc @dr
  jmp @mel
@dr:
  jsr bitof
  sta t0
  ldy #0
@d:
  phy
  lda [pp],y
  and t0
  beq @off
  jsr inst_y
  lda [pp],y
  and t0
  beq @on
  lda #3
  bra @s
@on:
  lda #2
  bra @s
@off:
  tya
  lsr a
  lsr a
  and #1
@s:
  ply
  sta st,y
  iny
  cpy #16
  bne @d
  bra @dim
@mel:
  sbc #8
  rep #$20
  and #3
  tax
  sep #$20
  lda a:tofs,x
  rep #$20
  and #$FF
  tay
  sep #$20
  ldx #0
@m:
  lda [pp],y
  beq @mo
  cmp #1
  beq @ms
  lda #4
  bra @mw
@ms:
  lda #5
  bra @mw
@mo:
  txa
  lsr a
  lsr a
  and #1
@mw:
  sta st,x
  iny
  inx
  cpx #16
  bne @m
@dim:                      ; pasos fuera del largo del patron
  jsr shown
  rep #$20
  and #$FF
  tax
  sep #$20
  lda f:S_PLEN,x
  rep #$20
  and #$FF
  tax
  sep #$20
@dl:
  cpx #16
  bcs @x
  lda #6
  sta st,x
  inx
  bra @dl
@x:
  rts

; col = tono de la pista t3, o gris si A (silencio) no es cero
lane_color:
  phx
  pha
  lda t3
  rep #$20
  and #$FF
  tax
  sep #$20
  lda a:lane_col,x
  sta col
  pla
  beq @x
  lda #GRAY
  sta col
@x:
  plx
  rts

; dibuja la fila t3: nombre y 16 celdas (cada par ocupa 3 tiles)
row:
  jsr row_x
  phx
  lda t3                   ; nombre, gris si esta en silencio
  asl a
  asl a
  rep #$20
  and #$FF
  clc
  adc #t_lanes
  tay
  sep #$20
  lda t3
  cmp #8
  bcs @mm
  jsr bitof
  and f:S_MUTE
  bra @mc
@mm:
  sbc #8
  jsr bitof
  and f:S_MUTEM
@mc:
  jsr lane_color
  plx
  phx
  inx
  inx
  lda #4
  sta t0
@name:
  lda $0000,y
  sta MAP,x
  clc
  adc #NLOW
  sta MAP+64,x
  lda col
  sta MAP+1,x
  sta MAP+65,x
  inx
  inx
  iny
  dec t0
  bne @name
  lda #$34                 ; paleta 5 bateria, 6 melodia
  sta col
  lda t3
  cmp #8
  bcc @pc
  lda #$38
  sta col
@pc:
  plx
  rep #$20
  txa
  clc
  adc #12
  tax
  sep #$20
  ldy #0
@p:
  lda st,y                 ; izquierda
  jsr @put
  lda st,y                 ; union: 7 x izquierda + derecha
  asl a
  asl a
  asl a
  sec
  sbc st,y
  clc
  adc st+1,y
  adc #7
  jsr @put
  lda st+1,y
  clc
  adc #56
  jsr @put
  iny
  iny
  cpy #16
  bne @p
  rts
@put:
  clc
  adc #64
  sta MAP,x
  adc #63
  sta MAP+64,x
  lda col
  sta MAP+1,x
  sta MAP+65,x
  inx
  inx
  rts

; linea de ayuda, o la celda bajo el cursor si es melodica
help:
  lda #GRAY
  sta col
  ldx #26*64+2
  lda msg
  beq @nomsg
  lda #YELLOW
  sta col
  lda msgn                 ; mensaje msgn
  asl a
  rep #$20
  and #$FF
  phx
  tax
  lda a:msgs,x
  plx
  tay
  sep #$20
  jmp puts
@nomsg:
  lda tab
  beq @seq
  cmp #3
  bne @tb
  lda cmix
  cmp #11
  bcc @tb
  ldy #t_hfx
  jmp puts
@tb:
  lda tab
  dec a
  asl a
  rep #$20
  and #$FF
  phx
  tax
  lda a:helps,x
  plx
  tay
  sep #$20
  jmp puts
@seq:
  lda cury
  cmp #8
  bcs @mel
  ldy #t_hdrum
  jmp puts
@mel:
  phx
  jsr cell_y
  stx t1
  plx
  lda [pp],y
  cmp #2
  jcc @empty
  pha
  lda #WHITE
  sta col
  lda t1
  sta trk
  pla
  phy
  jsr putnote
  inx
  inx
  lda #'I'
  jsr putc
  ply
  jsr inst_y
  lda [pp],y
  pha
  and #7
  ora #$30
  jsr putc
  inx
  inx
  pla
  lsr a
  lsr a
  lsr a
  lsr a
  beq @nofx
  rep #$20
  and #15
  phy
  clc
  adc #t_fx
  tay
  sep #$20
  lda $0000,y
  jsr putc
  ply
  jsr inst_y
  lda [pp],y
  jsr puthex
  bra @hm
@nofx:
  inx
  inx
  inx
  inx
  inx
  inx
@hm:
  lda #GRAY
  sta col
  inx
  inx
  ldy #t_hmel
  jmp puts
@empty:
  ldy #t_hempty
  jmp puts

; ------------------------------------------------------------
;  Sprites
oam_clear:
  ldx #0
@c:
  lda #$F0
  sta OAM+1,x
  inx
  inx
  inx
  inx
  cpx #512
  bne @c
  ldx #0
@h:
  stz OAMHI,x
  inx
  cpx #32
  bne @h
  rts

; t0 = x, t0+1 = y, t1 = tile, t1+1 = atributos
spr:
  ldx oamx
  rep #$20
  lda t0
  sta OAM,x
  lda t1
  sta OAM+2,x
  sep #$20
  inx
  inx
  inx
  inx
  stx oamx
  rts

sprites:
  jsr oam_clear
  ldx #0
  stx oamx
  lda #$0A                 ; los dos primeros son de 16x16
  sta OAMHI
  ; cursor
  lda tab
  beq @scur
  lda #$F0
  sta t0+1
  bra @cur
@scur:
  lda curx
  jsr step_x
  sta t0
  lda cury
  jsr lane_y
  sta t0+1
@cur:
  lda #2
  sta t1
  lda #$32
  sta t1+1
  jsr spr
  ; botella: salta con cada negra
  lda #244
  sta t0
  lda #3
  ldy #0
  pha
  lda play
  beq @still
  lda vstep
  and #3
  bne @still
  pla
  dec a
  dec a
  pha
@still:
  pla
  clc
  adc #1
  sta t0+1
  stz t1
  lda #$30
  sta t1+1
  jsr spr
  lda tab
  beq @lights
  jmp hilite
@lights:
  ; luces de cada fila
  stz t2
@l:
  lda t2
  rep #$20
  and #$FF
  tax
  sep #$20
  lda led,x
  beq @n
  dec led,x
  lda #40
  sta t0
  lda t2
  jsr lane_y
  clc
  adc #4
  sta t0+1
  lda #4
  sta t1
  lda #$32
  sta t1+1
  jsr spr
@n:
  inc t2
  lda t2
  cmp #11
  bne @l
  ; --- luz del cabezal
  lda play
  bne @on
  jmp htab_off
@on:
  lda vstep
  jsr step_x
  sta HTAB+4
  sta HTAB+7
  clc
  adc #10
  sta HTAB+5
  sta HTAB+8
  lda #32
  sta HTAB
  lda #$FF
  sta HTAB+1
  stz HTAB+2
  lda #127
  sta HTAB+3
  lda #49
  sta HTAB+6
  lda #1
  sta HTAB+9
  lda #$FF
  sta HTAB+10
  stz HTAB+11
  stz HTAB+12
  rts

htab_off:
  lda #1
  sta HTAB
  lda #$FF
  sta HTAB+1
  stz HTAB+2
  stz HTAB+3
  rts

step_x:                    ; A = paso -> A = x
  asl a
  asl a
  sta t2+1
  asl a
  clc
  adc t2+1
  adc #GX
  rts
lane_y:                    ; A = fila -> A = y
  asl a
  asl a
  asl a
  asl a
  clc
  adc #32
  rts

; ------------------------------------------------------------
magic:   .byte "BBS2"
bits:    .byte 1,2,4,8,16,32,64,128
tofs:    .byte 32,80,128,0
penta:   .byte 0,3,5,7,10,12,15,17
t_tabs:  .byte "SEQ",0,"TRK",0,"INS",0,"MIX",0,"SONG",0,"DEMO",0,"GAME",0
t_play:  .byte "PLAY ",0
t_stop:  .byte "STOP ",0
t_pat:   .byte "LOOP ",0
t_song:  .byte "SONG ",0
t_bpm:   .byte "BPM ",0
t_kits:  .byte "909",0,0,0,0,0,"808",0,0,0,0,0,"CHIP",0,0,0,0,"SYN",0
t_nums:  .byte "1     5     9     13",0
t_hdrum: .byte "A:STEP X:ACCENT SEL+LR:KIT",0
t_hmel:  .byte "B:NOTE Y:INST",0
t_hempty: .byte "A:NOTE X:OFF SEL+LR:KIT",0
t_htrk:  .byte "B+PAD:EDIT A:PUT X:OFF",0
t_hins:  .byte "B+PAD:TURN LR:SOUND A:LISTEN",0
t_hfx:   .byte "B+PAD:TURN  PAD:MOVE        ",0
t_hmix:  .byte "A:MUTE Y:SOLO X:ECHO LR:PAN",0
t_hsong: .byte "B+PAD:PATTERN A:INS X:DEL",0
t_hdemo: .byte "A:SELECT  START:PLAY",0
helps:   .word t_htrk, t_hins, t_hmix, t_hsong, t_hdemo, t_hgame
msgs:    .word t_done, t_again, t_copy, t_paste, t_none, t_saved
t_done:  .byte "SONG LOADED",0
t_again: .byte "PRESS A AGAIN TO CONFIRM",0
t_copy:  .byte "PATTERN COPIED",0
t_paste: .byte "PATTERN PASTED",0
t_none:  .byte "NOTHING THERE",0
t_saved: .byte "SONG SAVED",0
; un tono por grupo: kick y snare, hats, resto de la percusion, melodia
lane_col: .byte RED,RED,YELLOW,YELLOW,WHITE,WHITE,WHITE,WHITE,BLUE,BLUE,BLUE
tab_n:   .byte 3,5,3,2,4,3,2
tab_in:  .word in_seq, in_trk, in_ins, in_mix, in_song, in_demo, in_game
tab_draw: .word draw_seq, draw_trk, draw_ins, draw_mix, draw_song, draw_demo, draw_game
t_notes: .byte "C-C#D-D#E-F-F#G-G#A-A#B-"
t_fx:    .byte "-ASVRPDNC"
.include "splash.s"
.include "tabs.s"
