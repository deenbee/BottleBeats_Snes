; ============================================================
;  Pantalla de inicio: se ve mientras se cargan los samples.
;  splash: 0 apagada, 1 a la vista, 2 apagandose
splash_on:
  lda #$80
  sta $2100
  sta $2115
  ldx #$0000
  stx $2116
  ldx #SPL_M_ADR
  ldy #SPL_M_LEN
  lda #SPL_M/65536
  jsr vram
  ldx #$1000
  stx $2116
  ldx #SPL_T_ADR
  ldy #SPL_T_LEN
  lda #SPL_T/65536
  jsr vram
  ldx #$6000
  stx $2116
  ldx #SPL_O_ADR
  ldy #SPL_O_LEN
  lda #SPL_O/65536
  jsr vram
  stz $2121
  ldx #SPL_P_ADR
  stx $4302
  lda #SPL_P/65536
  sta $4304
  ldx #512
  stx $4305
  stz $4300
  lda #$22
  sta $4301
  lda #1
  sta $420B
  sta $2105
  sta $210B
  stz $2107
  lda #$03
  sta $2101
  lda #$FF
  sta $210E
  sta $210E
  lda #$11
  sta $212C
  ldx #0
  lda #$AA                 ; todos de 16x16
@h:
  sta OAMHI,x
  inx
  cpx #32
  bne @h
  ldx #0
  stx spt
  lda #1
  sta splash
  lda $4210
  lda #$80
  sta $4200
  rts

splash_off:                ; espera a que la pila este completa y apaga
  rep #$20
@w:
  lda spt
  cmp #165
  bcc @w
  sep #$20
  lda #15
  sta spb
  lda #2
  sta splash
@o:
  lda splash
  bne @o
  stz $4200
  lda #$80
  sta $2100
  rts

splash_nmi:                ; en la interrupcion: no toca las variables del programa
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
  lda splash
  cmp #2
  beq @out
  lda spt+1
  bne @full
  lda spt
  cmp #15
  bcc @b
@full:
  lda #15
@b:
  sta $2100
  bra @go
@out:
  dec spb
  lda spb
  sta $2100
  bne @go
  stz splash
  rts
@go:
  rep #$20
  inc spt
  lda spt
  asl a                    ; dos puntos por cuadro
@m:
  cmp #SP_PTS
  bcc @p
  sbc #SP_PTS
  bra @m
@p:
  sta spp
  ldx #0
  stx spi
  ldy #0                   ; Y = OAM
@s:
  lda spp                  ; punto de este pad en el recorrido
  asl a
  asl a
  tax
  lda a:sp_path,x
  sta OAM,y
  lda a:sp_path+2,x
  sta OAM+2,y
  ldx spi
  sep #$20
  lda OAM,y
  clc
  adc a:sp_pads,x
  sta OAM,y
  lda a:sp_pads+1,x
  sta OAM+3,y
  rep #$20
  lda spp
  clc
  adc #SP_PTS/SP_N
  cmp #SP_PTS
  bcc @k
  sbc #SP_PTS
@k:
  sta spp
  inx
  inx
  stx spi
  iny
  iny
  iny
  iny
  cpy #SP_N*4
  bne @s
  ldx #0                   ; la pila: un pad mas cada 7 cuadros
  lda #30
  sta spp
@l:
  lda spp
  cmp spt
  lda a:sp_pile,x
  bcc @in
  lda #$F000
@in:
  sta OAM,y
  lda a:sp_pile+2,x
  sta OAM+2,y
  lda spp
  clc
  adc #6
  sta spp
  iny
  iny
  iny
  iny
  inx
  inx
  inx
  inx
  cpx #SP_PILE*4
  bne @l
  lda #$F000
@z:
  sta OAM,y
  iny
  iny
  iny
  iny
  cpy #512
  bne @z
  sep #$20
  rts
