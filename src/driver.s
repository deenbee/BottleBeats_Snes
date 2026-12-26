; ============================================================
;  Motor de audio de Bottle Beats SNES (corre en el SPC700)
;
;  El SPC lleva el reloj de la cancion con su propio temporizador (2 ms), asi el
;  tempo no depende de la consola ni de la pantalla. La CPU le manda por adelantado
;  el paso siguiente; cuando el SPC lo toca, avisa subiendo un contador.
;
;  Puertos de la CPU: 0 = numero de orden, 1 = comando, 2 y 3 = datos.
;  Respuesta: 0 = ultimo orden atendido, 1 = pasos tocados, 2 = nivel de una pista
;  (pista x 16 + 0-15, rota cada 2 ms), 3 = $5A listo.
;
;  Kit 3 (SYN): bateria sintetizada. Cada golpe usa hasta dos voces, un tono con barrido y un ruido.
;
;  Voces: 0 bajo, 1 synth 1, 2 synth 2, 3 kick, 5 hats (se cortan entre si),
;         4, 6 y 7 el resto de la bateria, la que este libre.
; ============================================================
ESA = $D0                  ; eco: 96 ms, 12 KB hasta $FFFF
EDL = 6
PARM = $0100               ; valores de la cancion, los manda la CPU con el comando $19:
                           ; 0-127 instrumentos (2 bancos x 8 x 8 bytes)
P_VOL = PARM+128           ; 11 pistas: volumen 0-15
P_PAN = PARM+139           ; paneo 0-16
P_ECH = PARM+150           ; con eco
P_EV  = PARM+161           ; eco: volumen 0-15, repeticion 0-15, tiempo 1-6, filtro 0-3

.ram
seq:     .res 1
c0:      .res 1
c1:      .res 1
c2:      .res 1
ticks:   .res 1
tk:      .res 1
playing: .res 1
nextv:   .res 1
cnt:     .res 1
acc:     .res 2            ; tiempo acumulado, en 1/64 de 2 ms
len:     .res 2            ; largo del paso actual
kon:     .res 1
kof:     .res 1
eon:     .res 1
kitofs:  .res 1            ; kit x 64
instofs: .res 1            ; banco de instrumentos: 0 PC, 64 CHIP
dm:      .res 1
da:      .res 1
acf:     .res 1
ln:      .res 1
ki:      .res 1
rr:      .res 1
vreg:    .res 1            ; voz x 16
vmask:   .res 1
vl:      .res 1
pn:      .res 1
n0:      .res 1
i0:      .res 1
p0:      .res 1
nn:      .res 1
fx0:     .res 1
vx:      .res 1
t0:      .res 2
t1:      .res 2
ptr:     .res 2
pl:      .res 1
ph:      .res 1
; --- voces melodicas ---
act:     .res 3
posl:    .res 3            ; nota en semitonos, con fraccion
posh:    .res 3
tgt:     .res 3
sldl:    .res 3            ; velocidad del deslizamiento
sldh:    .res 3
vfx:     .res 3
vpar:    .res 3
phase:   .res 3
arpc:    .res 3
lev:     .res 3            ; brillo actual y final
levend:  .res 3
frate:   .res 3
fcnt:    .res 3
srcb:    .res 3
zone:    .res 3
vibd:    .res 3
fxc:     .res 3
gate:    .res 3
; --- mezcla de las 8 voces ---
vv:      .res 1
vuv:     .res 1
vvol:    .res 8            ; volumen propio del sonido
vfin:    .res 8            ; con el volumen de la pista
vtrk:    .res 8            ; pista que la usa
vhit:    .res 8            ; golpe recien tocado, para que el medidor no se lo pierda

; --- sinte de percusion, voces 3 a 7
dlo:     .res 5            ; lo que falta bajar del barrido
dhi:     .res 5
elo:     .res 5            ; tono final
ehi:     .res 5
dml:     .res 5            ; velocidad
dbu:     .res 5            ; golpes extra y espera
dgp:     .res 5
lay:     .res 1            ; 0 parte principal, 1 la otra
part:    .res 1            ; 0 tono, 1 ruido
lv:      .res 1
sm:      .res 1
sa:      .res 1
kst:     .res 1            ; voces que ya entraron en este paso

pkt = $E0                  ; paso siguiente (14 bytes)

.code
start:
  clrp
  mov x,#$FF               ; pila en $0100-$01FF
  mov sp,x
  mov a,#0
  mov x,#0
@z:
  mov (x)+,a
  cmp x,#$F0
  bne @z
  mov $f1,#$30             ; puertos en cero, temporizadores e IPL apagados
  mov $f4,#0
  mov $f5,#0
  mov $f6,#0
  mov $f7,#0
  mov x,#0
@d:
  mov a,!dspinit+x
  bmi @dd
  mov $f2,a
  inc x
  mov a,!dspinit+x
  mov $f3,a
  inc x
  bra @d
@dd:
  mov x,#0                 ; todas las voces calladas
@v:
  mov a,x
  xcn a
  mov y,#8
@v1:
  mov $f2,a
  mov $f3,#0
  inc a
  dbnz y,@v1
  inc x
  cmp x,#8
  bne @v
  ; memoria del eco en cero
  mov ptr,#0
  mov ptr+1,#ESA
  mov y,#0
  mov a,#0
@e:
  mov [ptr]+y,a
  inc y
  bne @e
  inc ptr+1
  bne @e
  mov $fa,#16              ; temporizador 0: 8000 / 16 = cada 2 ms
  mov $f1,#1
  mov x,#130               ; el retardo nuevo tarda hasta 240 ms en tomar efecto
@w:
  mov a,$fd
  beq @w
  dec x
  bne @w
  mov $f2,#$6c             ; FLG: sin mute, eco habilitado
  mov $f3,#0
  mov $f7,#$5a

main:
  mov a,$f4
  cmp a,$f4
  bne main
  cmp a,seq
  beq @nc
  mov seq,a
  call !command
  mov $f4,seq
@nc:
  mov a,$fd
  beq main
  mov ticks,a
@t:
  call !tick
  dbnz ticks,@t
  bra main

dspinit:
  .byte $6c,$20, $5c,$ff, $4c,0, $2d,0, $3d,0, $4d,0, $5d,>DIR, $6d,ESA, $7d,EDL
  .byte $0c,$4e, $1c,$4e, $2c,$1e, $3c,$1e, $0d,$38
  .byte $0f,$0c, $1f,$21, $2f,$2b, $3f,$2b, $4f,$13, $5f,$fe, $6f,$f3, $7f,$f9
  .byte $ff

; ------------------------------------------------------------
command:
  mov c0,$f5
  mov c1,$f6
  mov c2,$f7
  mov a,c0
  cmp a,#$10
  bcs @hi
  asl a                    ; 0-6: dos bytes del paso siguiente
  mov x,a
  mov a,c1
  mov pkt+x,a
  mov a,c2
  mov pkt+1+x,a
  ret
@hi:
  setc
  sbc a,#$10
  asl a
  mov x,a
  jmp [!ctab+x]
ctab:
  .word c_commit, c_play, c_stop, c_drum, c_note, c_note, c_note, c_hold, c_kit, c_par, c_dpar
c_commit:
  mov nextv,#1
  ret
c_hold:                    ; se va a reescribir el paso siguiente
  mov nextv,#0
  ret
c_play:
  mov a,#0
  mov acc,a
  mov acc+1,a
  mov len,a
  mov len+1,a
  mov playing,#1
  ret
c_stop:
  mov playing,#0
  mov nextv,#0
  mov kof,#$07
  mov x,#2
  mov a,#0
@s:
  mov act+x,a
  dec x
  bpl @s
  ret
c_drum:                    ; prueba de bateria: filas y acentos
  mov dm,c1
  mov da,c2
  call !drums
  jmp !drums2
c_note:                    ; prueba de nota en la voz comando - $14
  mov n0,c1
  mov i0,c2
  mov p0,#0
  mov a,c0
  setc
  sbc a,#$14
  mov x,a
  call !trig
  mov a,#40                ; 320 ms
  mov gate+x,a
  ret
c_kit:
  mov a,c1
  xcn a
  asl a
  asl a
  mov kitofs,a
  cmp a,#128
  beq @chip
  mov a,#0
@chip:
  lsr a
  mov instofs,a
  ret
c_dpar:                    ; sinte de percusion: valor c2 en la posicion c1
  mov x,c1
  mov a,c2
  mov !DPAR+x,a
  ret
c_par:                     ; valor c2 en la posicion c1
  mov x,c1
  mov a,c2
  mov !PARM+x,a
  mov a,x
  bpl @x
  cmp a,#161
  bcs @echo
  and a,#127               ; pista: se aplica ya a las voces que la tocan
@t:
  cmp a,#11
  bcc @m
  sbc a,#11
  bra @t
@m:
  mov t1,a
  mov x,#7
@v:
  mov a,vtrk+x
  cmp a,t1
  bne @n
  call !vmix
@n:
  dec x
  bpl @v
@x:
  ret
@echo:
  mov a,!P_EV
  mov y,#5
  mul ya
  mov $f2,#$2c
  mov $f3,a
  mov $f2,#$3c
  mov $f3,a
  mov a,!P_EV+1
  mov y,#6
  mul ya
  mov $f2,#$0d
  mov $f3,a
  mov a,!P_EV+2
  mov $f2,#$7d
  mov $f3,a
  mov a,!P_EV+3            ; los 8 coeficientes del filtro
  asl a
  asl a
  asl a
  mov x,a
  mov $f2,#$0f
@f:
  mov a,!firs+x
  mov $f3,a
  inc x
  clrc
  adc $f2,#$10
  bpl @f
  ret

; ------------------------------------------------------------
;  Cada 2 ms
tick:
  inc tk
  inc vuv                  ; nivel de una voz: |salida| x volumen
  mov a,vuv
  cmp a,#9                 ; 9 turnos para 8 voces: 18 ms, asi no coincide siempre con el mismo punto de la pantalla
  bcc @vt
  mov a,#0
  mov vuv,a
@vt:
  cmp a,#8
  beq @nvu
  mov x,a
  xcn a
  or a,#9
  mov $f2,a
  mov a,$f3
  bpl @pos
  eor a,#$ff
  inc a
@pos:
  mov y,a
  mov a,vfin+x
  mul ya
  mov a,y
  cmp a,vhit+x
  bcs @loud
  mov y,vhit+x
@loud:
  lsr vhit+x               ; se apaga en varias lecturas: la pantalla puede perderse alguna
  mov a,!vutab+y
  mov t0,a
  mov a,vtrk+x
  xcn a
  or a,t0
  mov $f6,a
@nvu:
  mov a,playing
  beq @voices
  clrc
  adc acc,#64
  adc acc+1,#0
  movw ya,acc
  cmpw ya,len
  bcc @voices
  mov a,nextv              ; si el paso no llego, espera sin perder tiempo
  beq @voices
  movw ya,acc
  subw ya,len
  movw acc,ya
  mov nextv,#0
  mov len,pkt+11
  mov len+1,pkt+12
  mov dm,pkt
  mov da,pkt+1
  call !drums
  mov x,#0
  mov n0,pkt+2
  mov i0,pkt+3
  mov p0,pkt+4
  call !trig
  mov x,#1
  mov n0,pkt+5
  mov i0,pkt+6
  mov p0,pkt+7
  call !trig
  mov x,#2
  mov n0,pkt+8
  mov i0,pkt+9
  mov p0,pkt+10
  call !trig
  inc cnt
  mov $f5,cnt
  call !drums2
@voices:
  mov a,tk                 ; cada voz melodica se actualiza cada 8 ms
  and a,#3
  cmp a,#3
  beq @flush
  mov x,a
  call !voice
@flush:
  call !dupd
flush:
  mov a,kon
  or a,kof
  beq @x
  mov a,kon
  eor a,#$ff
  and a,kof
  mov $f2,#$5c
  mov $f3,a
  mov $f2,#$4c
  mov $f3,kon
  mov kon,#0
  mov kof,#0
@x:
  ret

; ------------------------------------------------------------
;  Bateria: dm = filas, da = acentos
drums:
  mov lay,#0
  mov kst,#0
  cmp kitofs,#192
  bne drow
  mov sm,dm                ; SYN: primero la parte principal de cada fila
  mov sa,da
  call !drow
  jmp !flush               ; suena ya, sin esperar a lo que falta calcular
drums2:                    ; despues de la melodia, la parte secundaria
  cmp kitofs,#192
  beq @go
  ret
@go:
  call !flush
  mov dm,sm
  mov da,sa
  mov lay,#1
  call !drow
  jmp !flush
drow:
  mov x,#0
@l:
  mov acf,#0
  lsr da
  rol acf
  lsr dm
  bcc @n
  mov ln,x
  call !drum
  mov x,ln
@n:
  inc x
  cmp x,#8
  bne @l
  ret

drum:
  mov a,x                  ; entrada del kit: kit x 64 + fila x 8
  asl a
  asl a
  asl a
  clrc
  adc a,kitofs
  mov ki,a
  cmp kitofs,#192
  bne @smp
  jmp !dsyn
@smp:
  mov y,#3                 ; kick
  cmp x,#0
  beq @got
  mov y,#5                 ; hats
  cmp x,#2
  beq @got
  cmp x,#3
  beq @got
  call !pick
@got:
  call !vset
  mov x,ki
  or a,#4                  ; sample
  mov $f2,a
  mov a,!KITS+x
  mov $f3,a
  inc $f2                  ; sin ADSR
  mov $f3,#0
  inc $f2
  inc $f2                  ; GAIN fijo
  mov $f3,#$7f
  mov a,vreg
  or a,#2
  mov $f2,a
  mov a,!KITS+1+x
  mov $f3,a
  inc $f2
  mov a,!KITS+2+x
  mov $f3,a
  mov a,!KITS+3+x
  mov x,vv                 ; un sample no lleva barrido ni golpes extra
  mov y,#0
  mov dlo-3+x,y
  mov dhi-3+x,y
  mov dbu-3+x,y
dvol:                      ; A = volumen: termina el golpe en la voz vv
  mov y,#127
  cmp acf,#0
  bne @acc
  mov y,#88
@acc:
  mul ya                   ; volumen x acento x 2 / 256
  mov a,y
  asl a
  mov x,vv
  mov vvol+x,a
  mov a,ln
  mov vtrk+x,a
  call !vmix
  mov a,vfin+x
  lsr a
  lsr a
  mov vhit+x,a
  or kst,vmask
  or kon,vmask
  ret

vset:                      ; prepara la voz Y; vuelve con A = vreg
  mov vv,y
  mov a,y
  mov x,a
  mov a,!bits+x
  mov vmask,a
  mov a,y
  xcn a
  mov vreg,a
  ret

pick:                      ; Y = voz 4, 6 o 7, la que este callada. Acarreo si no hay lugar para la parte secundaria
  mov y,#3
@s:
  call !nextrr
  and a,kst
  bne @b
  mov a,!avoice+x
  xcn a
  or a,#8                  ; envolvente
  mov $f2,a
  mov a,$f3
  cmp a,#3
  bcc @use
@b:
  dbnz y,@s
  mov a,lay
  beq @cut
  setc
  ret
@cut:
  mov y,#3                 ; todas ocupadas: cortar una, pero no la que acaba de entrar en este paso
@s2:
  call !nextrr
  and a,kst
  beq @use
  dbnz y,@s2
@use:
  mov x,rr
  mov a,!avoice+x
  mov y,a
  clrc
  ret

; ------------------------------------------------------------
;  Sinte de percusion: la parte 'lay' de la fila X
dsyn:
  mov a,!dpri+x
  eor a,lay
  mov part,a
  mov y,ki
  mov a,!KITS+4+y
  mov x,part
  beq @t
  xcn a
  bra @l
@t:
  mov t0,a
  mov a,!KITS+y
  and a,#7
  beq @no
  mov a,t0
@l:
  and a,#15
  bne @on
@no:
  ret
@on:
  mov lv,a
  mov x,ln
  mov a,part
  bne @nz
  mov y,#3
  cmp x,#0
  beq @got
  bra @pool
@nz:
  mov y,#5                 ; el ruido de los hats se corta entre si
  cmp x,#2
  beq @got
  cmp x,#3
  beq @got
@pool:
  call !pick
  bcs @no
@got:
  call !vset
  mov y,ki
  mov a,part
  bne @noise
  mov a,!KITS+1+y
  mov nn,a
  mov x,a
  call !phalf
  movw ya,t1
  movw ptr,ya              ; tono final
  mov y,ki
  mov a,!KITS+2+y
  clrc
  adc a,nn
  cmp a,#72
  bcc @s
  mov a,#71
@s:
  mov x,a
  call !phalf              ; tono inicial
  movw ya,t1
  subw ya,ptr
  mov x,vv
  mov dlo-3+x,a
  mov dhi-3+x,y
  mov y,ki
  mov a,!KITS+3+y
  mov pl,a
  and a,#15
  mov x,a
  mov a,!dmt+x
  mov x,vv
  mov dml-3+x,a
  mov a,#0
  mov dbu-3+x,a
  mov a,!KITS+y
  and a,#7
  mov x,a
  mov a,!dwav+x
  mov t0,a
  mov a,pl
  xcn a
  bra @go
@noise:
  mov a,!KITS+5+y
  mov pl,a
  and a,#31
  asl a
  mov x,a
  mov a,pl
  xcn a
  lsr a
  lsr a
  and a,#3
  mov pl,a
  cmp a,#3
  beq @half
  call !pfull
  bra @pp
@half:
  call !phalf
@pp:
  movw ya,t1
  movw ptr,ya
  mov x,pl
  mov a,!dnsr+x
  mov t0,a
  mov x,vv
  mov a,#0
  mov dlo-3+x,a
  mov dhi-3+x,a
  mov a,#6
  mov dgp-3+x,a
  mov y,ki
  mov a,!KITS+6+y
  mov pl,a
  xcn a
  and a,#3
  mov dbu-3+x,a
  mov a,pl
@go:                       ; t0 sample, A caida, t1 tono inicial, ptr final
  and a,#15
  mov t0+1,a
  mov x,vv
  mov a,ptr
  mov elo-3+x,a
  mov a,ptr+1
  mov ehi-3+x,a
  mov a,vreg
  or a,#2
  mov $f2,a
  mov $f3,t1
  inc $f2
  mov $f3,t1+1
  inc $f2
  mov $f3,t0
  inc $f2
  mov $f3,#$ff             ; ataque inmediato
  inc $f2
  mov a,#31
  setc
  sbc a,t0+1
  or a,#$e0                ; y caida exponencial
  mov $f3,a
  mov a,lv
  asl a
  asl a
  asl a
  jmp !dvol

pfull:                     ; t1 = tono de la nota X
  mov a,!PTL+x
  mov t1,a
  mov a,!PTH+x
  mov t1+1,a
  bra plim
phalf:                     ; igual, para las ondas de 64 muestras
  mov a,!PTL+x
  mov t1,a
  mov a,!PTH+x
  mov t1+1,a
  lsr t1+1
  ror t1
plim:
  cmp t1+1,#$40
  bcc @x
  mov t1,#$ff
  mov t1+1,#$3f
@x:
  ret

dupd:                      ; cada 2 ms: barridos y golpes extra
  mov x,#7
@v:
  mov a,dlo-3+x
  or a,dhi-3+x
  beq @nb
  mov y,dhi-3+x
  mov a,dml-3+x
  mul ya
  movw t0,ya
  mov y,dlo-3+x
  mov a,dml-3+x
  mul ya
  mov a,y
  mov y,#0
  addw ya,t0
  mov dlo-3+x,a
  mov dhi-3+x,y
  mov t0+1,y
  clrc
  adc a,elo-3+x
  mov t0,a
  mov a,t0+1
  adc a,ehi-3+x
  mov t0+1,a
  mov a,x
  xcn a
  or a,#2
  mov $f2,a
  mov $f3,t0
  inc $f2
  mov $f3,t0+1
@nb:
  mov a,dbu-3+x
  beq @n
  dec dgp-3+x
  bne @n
  mov a,#6
  mov dgp-3+x,a
  dec dbu-3+x
  mov a,!bits+x
  or a,kon
  mov kon,a
@n:
  dec x
  cmp x,#2
  bne @v
  ret

nextrr:                    ; siguiente voz libre: A = su bit
  mov x,rr
  inc x
  cmp x,#3
  bne @o
  mov x,#0
@o:
  mov rr,x
  mov a,!amask+x
  ret

setecho:                   ; A = 0 seco, otro = con eco
  and a,#1
  beq @dry
  or eon,vmask
  bra @w
@dry:
  mov a,vmask
  eor a,#$ff
  and a,eon
  mov eon,a
@w:
  mov $f2,#$4d
  mov $f3,eon
  ret

; volumen, paneo y eco de la voz X segun su pista (conserva X)
vmix:
  mov vv,x
  mov a,!bits+x
  mov vmask,a
  mov a,x
  xcn a
  mov vreg,a
  mov a,vtrk+x
  mov x,a
  mov a,!P_PAN+x
  mov pn,a
  mov a,!P_ECH+x
  call !setecho
  mov a,!P_VOL+x
  mov y,#17
  mul ya
  mov x,vv
  mov y,a
  mov a,vvol+x
  mul ya
  mov a,y
  mov vfin+x,a
  mov vl,a
  mov x,pn
  mov a,!panl+x
  mov y,vl
  mul ya
  mov $f2,vreg
  mov $f3,y
  mov a,!panr+x
  mov y,vl
  mul ya
  inc $f2
  mov $f3,y
  mov x,vv
  ret

; ------------------------------------------------------------
;  Dispara la celda n0 / i0 / p0 en la voz melodica X (la conserva)
trig:
  mov a,n0
  bne @on
  ret
@on:
  mov vx,x
  mov a,!bits+x
  mov vmask,a
  mov a,x
  xcn a
  mov vreg,a
  mov a,n0
  cmp a,#1
  bne @note
  or kof,vmask             ; OFF
  mov a,#0
  mov act+x,a
  ret
@note:
  setc
  sbc a,#2
  cmp x,#0
  beq @bass
  clrc
  adc a,#12
@bass:
  mov nn,a
  mov a,#0
  mov gate+x,a
  mov fxc+x,a
  mov arpc+x,a
  mov a,i0
  xcn a
  and a,#15
  mov fx0,a
  mov vfx+x,a
  mov a,p0
  mov vpar+x,a
  mov a,fx0
  cmp a,#2                 ; deslizar: cambia el destino, sin atacar de nuevo
  bne @hit
  mov a,act+x
  beq @hit
  mov a,nn
  mov tgt+x,a
  mov a,p0
  mov y,#4
  mul ya
  mov sldl+x,a
  mov a,y
  mov sldh+x,a
  ret
@hit:
  mov a,nn
  mov posh+x,a
  mov tgt+x,a
  mov a,#0
  mov posl+x,a
  mov sldl+x,a
  mov sldh+x,a
  mov phase+x,a
  inc a
  mov act+x,a
  ; zona de la onda segun la nota
  mov y,#0
  mov a,nn
  cmp a,#23
  bcc @z
  inc y
  cmp a,#47
  bcc @z
  inc y
@z:
  mov a,y
  mov zone+x,a
  asl a
  asl a
  asl a
  mov t0,a
  ; instrumento
  mov a,i0
  and a,#7
  asl a
  asl a
  asl a
  clrc
  adc a,instofs
  mov y,a
  mov a,!PARM+y
  mov t0+1,a
  clrc
  adc a,t0
  mov srcb+x,a
  mov a,!PARM+1+y
  mov t1,a
  xcn a
  and a,#15
  mov levend+x,a
  mov a,t1
  and a,#15
  mov lev+x,a
  mov a,!PARM+2+y
  mov frate+x,a
  mov fcnt+x,a
  mov a,!PARM+7+y
  xcn a
  and a,#15
  mov vibd+x,a
  mov a,fx0                ; timbre del paso
  cmp a,#6
  bne @nd
  mov a,t0+1
  cmp a,#48                ; las familias con filtro tienen 8 brillos
  mov a,p0
  bcs @duty
  asl a
  inc a
@duty:
  and a,#7
  mov lev+x,a
  mov a,frate+x
  bne @nd
  mov a,lev+x
  mov levend+x,a
@nd:
  mov a,vreg
  or a,#4
  mov $f2,a
  mov a,srcb+x
  clrc
  adc a,lev+x
  mov $f3,a
  inc $f2
  mov a,!PARM+3+y
  mov $f3,a
  inc $f2
  mov a,!PARM+4+y
  mov $f3,a
  mov x,vx
  mov a,!PARM+5+y
  mov vvol+x,a
  mov a,x
  clrc
  adc a,#8
  mov vtrk+x,a
  call !vmix
  mov a,vfin+x
  lsr a
  lsr a
  mov vhit+x,a
  or kon,vmask
  jmp !pitch

; ------------------------------------------------------------
;  Voz melodica X, cada 8 ms
voice:
  mov a,act+x
  bne @on
  ret
@on:
  mov vx,x
  mov a,!bits+x
  mov vmask,a
  mov a,x
  xcn a
  mov vreg,a
  mov a,gate+x             ; fin de una prueba
  beq @ng
  dec gate+x
  bne @ng
@off:
  or kof,vmask
  mov a,#0
  mov act+x,a
  ret
@ng:
  ; --- brillo: un nivel mas cerca del final
  mov a,frate+x
  beq @nf
  dec fcnt+x
  bne @nf
  mov fcnt+x,a
  mov a,lev+x
  cmp a,levend+x
  beq @nf
  bcs @dn
  inc lev+x
  bra @wr
@dn:
  dec lev+x
@wr:
  mov a,vreg
  or a,#4
  mov $f2,a
  mov a,srcb+x
  clrc
  adc a,lev+x
  mov $f3,a
@nf:
  ; --- cortar y repetir
  mov a,vfx+x
  cmp a,#8
  beq @cut
  cmp a,#4
  bne @slide
@cut:
  mov a,vpar+x
  beq @slide
  asl a                    ; unidades de 16 ms, como un cuadro de la NES
  mov t0,a
  inc fxc+x
  mov a,fxc+x
  cmp a,t0
  bcc @slide
  mov a,#0
  mov fxc+x,a
  mov a,vfx+x
  cmp a,#8
  beq @off
  or kon,vmask
@slide:
  mov a,sldl+x
  or a,sldh+x
  beq @pit
  mov a,posh+x
  cmp a,tgt+x
  bcs @down
  mov a,posl+x
  clrc
  adc a,sldl+x
  mov posl+x,a
  mov a,posh+x
  adc a,sldh+x
  mov posh+x,a
  cmp a,tgt+x
  bcc @pit
  bra @there
@down:
  mov a,posl+x
  setc
  sbc a,sldl+x
  mov posl+x,a
  mov a,posh+x
  sbc a,sldh+x
  mov posh+x,a
  bmi @there
  cmp a,tgt+x
  bcs @pit
@there:
  mov a,tgt+x
  mov posh+x,a
  mov a,#0
  mov posl+x,a
  mov sldl+x,a
  mov sldh+x,a
@pit:
; ------------------------------------------------------------
;  Escribe el tono de la voz X: nota + arpegio + vibrato
pitch:
  mov a,posl+x
  mov pl,a
  mov a,posh+x
  mov ph,a
  mov a,vfx+x
  cmp a,#1
  bne @narp
  mov a,arpc+x             ; 0,1 nota  2,3 X  4,5 Y
  mov y,a
  inc a
  cmp a,#6
  bne @a6
  mov a,#0
@a6:
  mov arpc+x,a
  mov a,vpar+x
  cmp y,#2
  bcc @narp
  cmp y,#4
  bcs @ay
  xcn a
@ay:
  and a,#15
  clrc
  adc a,ph
  mov ph,a
@narp:
  mov a,vfx+x
  cmp a,#3
  bne @iv
  mov a,vpar+x
  and a,#15
  mov t1,a
  mov a,vpar+x
  xcn a
  and a,#15
  bra @vib
@iv:
  mov a,vibd+x
  mov t1,a
  mov a,#3
@vib:
  asl a
  asl a
  clrc
  adc a,phase+x
  mov phase+x,a
  mov a,t1
  beq @nv
  mov a,phase+x
  xcn a                    ; fase / 8, media onda de 16
  mov y,a
  mov a,phase+x
  lsr a
  lsr a
  lsr a
  and a,#15
  mov y,a
  mov a,!sine+y
  mov y,t1
  mul ya
  movw t0,ya
  lsr t0+1
  ror t0
  lsr t0+1
  ror t0
  lsr t0+1
  ror t0
  mov a,phase+x
  bmi @vn
  mov a,pl
  clrc
  adc a,t0
  mov pl,a
  bcc @nv
  inc ph
  bra @nv
@vn:
  mov a,pl
  setc
  sbc a,t0
  mov pl,a
  bcs @nv
  dec ph
@nv:
  mov a,ph
  bpl @p1
  mov a,#0
@p1:
  cmp a,#94
  bcc @p2
  mov a,#94
@p2:
  mov x,a
  ; t1 = diferencia con el semitono siguiente
  mov a,!PTL+1+x
  setc
  sbc a,!PTL+x
  mov t1,a
  mov a,!PTH+1+x
  sbc a,!PTH+x
  mov y,pl
  mul ya                   ; parte alta x fraccion
  movw t0,ya
  mov a,t1
  mov y,pl
  mul ya
  mov a,y
  mov y,#0
  addw ya,t0
  movw t0,ya
  mov a,!PTL+x
  mov t1,a
  mov a,!PTH+x
  mov t1+1,a
  movw ya,t0
  addw ya,t1
  movw t0,ya
  mov x,vx
  mov a,zone+x
  beq @up
  cmp a,#2
  bne @w
  lsr t0+1
  ror t0
  bra @w
@up:
  asl t0
  rol t0+1
@w:
  cmp t0+1,#$40
  bcc @ok
  mov t0,#$ff
  mov t0+1,#$3f
@ok:
  mov a,vreg
  or a,#2
  mov $f2,a
  mov $f3,t0
  inc $f2
  mov $f3,t0+1
  ret

; ------------------------------------------------------------
bits:   .byte 1,2,4,8,16,32,64,128
dpri:   .byte 0,1,1,1,1,0,0,1   ; parte principal de cada fila: 0 tono, 1 ruido
amask:  .byte $10,$40,$80
avoice: .byte 4,6,7
panl:   .byte 255,255,250,243,235,225,213,199,181,162,141,118,95,72,48,24,0
panr:   .byte 0,24,48,72,95,118,141,162,181,199,213,225,235,243,250,255,255
sine:   .byte 0,25,49,71,90,106,117,125,127,125,117,106,90,71,49,25
vutab:  .byte 0,1,4,5,6,7,8,9,9,9,10,10,10,11,11,11,12,12,12,12,12,12,13,13,13,13,13,13,14,14,14,14,14,14,14,14,14,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15
