; ============================================================
;  Bottle Arena con Super FX: la parte de la CPU
;  Mientras el chip trabaja es duenio del ROM y de la RAM del cartucho: la CPU espera desde la RAM interna
;  y los NMI van a $0108. Vista de 224 x 128 en el fondo 2, con dos paginas en la VRAM.
; ============================================================
FXNMI = $0108              ; ahi manda el chip los NMI cuando tiene el ROM
FXTAB = $70C000
FXHD  = $0400
FXSCR = $708000

fx_init:
  ldx #fxend-fxnmi-1       ; rutinas que corren en la RAM interna
@c:
  lda a:fxnmi,x
  sta FXNMI,x
  dex
  bpl @c
  ldx #0                   ; las tablas de HDMA tampoco pueden quedar en el ROM
@h:
  lda a:argrad,x
  sta FXHD,x
  inx
  cpx #192
  bne @h
  ldx #23
@h2:
  lda a:artm,x
  sta FXHD+192,x
  dex
  bpl @h2
  ldx #FXHD
  stx $4322
  ldx #FXHD+192
  stx $4342
  lda #FXTB/65536          ; tablas a la RAM del cartucho
  sta sp3+2
  ldx #FXTB_ADR
  stx sp3
  ldx #0
@t:
  phx
  jsr poll
  plx
@t1:
  txy
  rep #$20
  lda [sp3],y
  sta f:FXTAB,x
  sep #$20
  inx
  inx
  cpx #FXTB_LEN
  beq @done
  txa
  bne @t1
  bra @t
@done:
  lda #$80                 ; sin IRQ, 21 MHz, pantalla en $8000
  sta $3037
  lda #1
  sta $3039
  lda #$20
  sta $3038
  lda #$09                 ; modo 1 en toda la pantalla
  sta $2105
  lda #$05
  sta $210B
  lda #$1C
  sta $2108
  stz $210D
  stz $210D
  lda #$FF
  sta $210E
  sta $210E
  sta $2110
  sta $2110
  stz $210F
  stz $210F
  lda #$33                 ; suma de color tambien en el fondo 2
  sta $2131
  lda #$23                 ; ventana del tamano de la vista: afuera, negro y sin sprites
  sta $2125
  lda #$50
  sta $2130
  ldx #$2601
  stx $4370
  ldx #FXHD+203
  stx $4372
  stz $4374
  lda #$10
  sta $212E
  lda #80
  sta $2121
  ldx #FXPL_ADR
  ldy #32
  lda #FXPL/65536
  jsr cgram
  ldx #$4000               ; textos en blanco
  stx $2116
  ldx #MAP
  ldy #1792
  lda #0
  jsr vram
  ; --- mapas de las dos paginas: tiles numerados por columna, como los escribe el chip
  ldx #$1C00
  ldy #$1400
  jsr @map
  ldx #$3C00
  ldy #$1600
@map:
  sty t2                   ; primer tile con la paleta 5
  stx $2116
  rep #$20
  ldx #1024
@z:
  lda #$1400+448           ; vacio
  sta $2118
  dex
  bne @z
  sep #$20
  lda #0
@row:
  sta t3
  rep #$20
  and #$FF                 ; fila 6 en adelante, columna 2
  asl a
  asl a
  asl a
  asl a
  asl a
  adc #6*32+2
  sta t0
  lda t2
  cmp #$1600
  lda t0
  bcc @p0
  ora #$3C00
  bra @p1
@p0:
  ora #$1C00
@p1:
  sta $2116
  lda t3
  and #$FF
  clc
  adc t2
  ldx #28
@t2:
  sta $2118
  clc
  adc #16
  dex
  bne @t2
  sep #$20
  lda t3
  inc a
  cmp #16
  bne @row
  ldx #14336/2             ; tile vacio de cada pagina
  jsr @e
  ldx #$2000+7168
@e:
  stx $2116
  ldy #16
@e1:
  stz $2118
  stz $2119
  dey
  bne @e1
  rts

fx_render:
  rep #$20
  lda e_x
  sta f:$70FFA0
  lda e_y
  sta f:$70FFA2
  lda a_h
  asl a
  asl a
  sta f:$70FFA4
  lda #0
  sta f:$70FFA6
  sep #$20
  lda #GSUP/65536
  sta $3034
  ldx #G_CLEAR
  jsr FXRUN
@slice:                    ; de a 28 rayos, para atender la musica en el medio
  jsr poll
  rep #$20
  lda f:$70FFA6
  clc
  adc #28
  sta f:$70FFA8
  sep #$20
  ldx #G_RAYS
  jsr FXRUN
  lda f:$70FFA6
  cmp #112
  bcc @slice
  ; --- distancias, para tapar los sprites
  ldy #0
@zs:                       ; una de cada dos: cada celda de la tabla son 4 pixeles
  rep #$20
  tyx
  lda f:$70FDC2,x
  pha
  tya
  lsr a
  tax
  pla
  sta zbuf+8,x
  sep #$20
  iny
  iny
  iny
  iny
  cpy #224
  bne @zs
  ldx #0                   ; fuera de la vista: nada
@zo:
  stz zbuf,x
  stz zbuf+120,x
  inx
  cpx #8
  bne @zo
  jsr poll
  ; --- la imagen pasa a la RAM interna, lejos del vblank para no demorarlo
  lda a_buf
  asl a
  asl a
  asl a
  asl a
  asl a
  asl a
  stz $2181
  sta $2182
  lda #1
  sta $2183
  stz $4350
  lda #$80
  sta $4351
  ldx #FXSCR&65535
  stx $4352
  lda #$70
  sta $4354
  lda #7
  sta t0
@cp:
  lda $213F
  lda $2137
  lda $213D
  xba
  lda $213D
  and #1
  bne @cp                  ; linea 256 o mas: vblank en 50 Hz
  xba
  cmp #205
  bcs @cp
  ldx #2048
  stx $4355
  lda #$20
  sta $420B
  dec t0
  bne @cp
  rts

; ------------------------------------------------------------
;  Desde aca corre copiado en $0108: solo saltos relativos, registros y RAM interna
fxnmi:
  rep #$30
  pha
  phx
  phy
  phb
  phk
  plb
  sep #$20
  lda $4210
  inc frame
  jsr FXUP
  rep #$30
  plb
  ply
  plx
  pla
  rti
.a8
fxup:
  lda a_red
  ora #$20
  sta $2132
  lda a_pend
  bne @go
  rts
@go:
  ldx #$1801
  stx $4300
  lda #$7F
  sta $4304
  lda a_pend
  cmp #2
  beq @c2
  bcc @c3
  ldx #$0000               ; tercios: 4864, 4864 y 4608 bytes
  ldy #$0000
  bra @dma
@c2:
  ldx #$1300
  ldy #$0980
  bra @dma
@c3:
  ldx #$2600
  ldy #$1300
@dma:
  rep #$20
  lda a_show
  and #1
  beq @p0
  txa
  ora #$4000
  tax
  tya
  ora #$2000
  tay
@p0:
  stx $4302
  sty $2116
  lda #4864
  cpx #$2600
  beq @last
  cpx #$6600
  bne @len
@last:
  lda #4608
@len:
  sta $4305
  sep #$20
  lda #1
  sta $420B
  dec a_pend
  beq @flip
  rts
@flip:
  lda a_show
  asl a
  asl a
  asl a
  asl a
  asl a
  ora #$1C
  sta $2108
  ldx #$0000
  stx $2102
  ldx #OAM
  stx $4302
  stz $4304
  ldx #544
  stx $4305
  ldx #$0400
  stx $4300
  lda #1
  sta $420B
  ldx #$1801
  stx $4300
  ldx #$4020               ; renglones 1-2 y 25-26
  stx $2116
  ldx #MAP+64
  stx $4302
  ldx #128
  stx $4305
  lda #1
  sta $420B
  ldx #$4320
  stx $2116
  ldx #MAP+25*64
  stx $4302
  ldx #128
  stx $4305
  sta $420B
  lda #$94
  sta $420C
  lda #$0F
  sta $2100
  rts
fxrun:                     ; X = direccion del programa del chip
  lda #$19                 ; el chip toma ROM y RAM; 16 colores, 128 lineas
  sta $303A
  stx $301E
@w:
  lda $3030
  and #$20
  bne @w
  lda #$01
  sta $303A
  rts
fxend:
FXUP  = FXNMI+fxup-fxnmi
FXRUN = FXNMI+fxrun-fxnmi
