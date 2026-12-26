<h1 align="center">Bottle Beats SNES</h1>

<p align="center">
  A step sequencer that runs on the Super Nintendo, with 909, 808 and NES-style chiptune kits, and three games that follow your song.<br>
  Based on <a href="https://github.com/deenbee/BottleBeats">Bottle Beats mini</a> (PC) and <a href="https://github.com/deenbee/BottleBeats_Nes">Bottle Beats NES</a>.
</p>

<p align="center">
  <a href="https://github.com/deenbee/BottleBeats_Snes/raw/main/build/bottlebeats.sfc"><b>⬇ Download the ROM</b></a> ·
  <a href="https://github.com/deenbee/BottleBeats_Snes/raw/main/build/bottlebeats_fx.sfc">Super FX version</a> ·
  <a href="#español">Español</a>
</p>

<p align="center"><img src="docs/screenshots/seq.png" alt="SEQ grid playing the Techno demo" width="512"></p>

## Features

- 8 drum rows, bass and 2 synths, 16 steps, 32 patterns, songs of up to 128 positions
- Three kits, always loaded, so switching never stops the music:
  - **909** and **808**: samples from Bottle Beats mini
  - **CHIP**: noise, triangle and pulse waves in the style of the NES
- 909 and 808 use saw and square synths with a resonant filter sweep, built from 8 versions of each wave
- Seven tabs: step grid, tracker with 8 effects, instrument editor, mixer with level meters, song editor, demos and games
- Volume, pan, mute, solo and hardware echo for each track
- 40 to 250 BPM with swing. The sound chip keeps its own time, so the tempo is the same at 50 and 60 Hz
- The song is saved automatically in battery-backed RAM, with two extra slots to keep songs
- 8 demo songs
- Three games driven by the song that is playing

| Demo | BPM | Kit |
|---|---|---|
| Techno | 130 | 909 |
| Drum n Bass | 174 | 909 |
| Bottle Quest | 150 | CHIP |
| Midnight Glass | 112 | 808 |
| Acid Bottle | 138 | 909 |
| Glass House | 124 | 909 |
| Cumbia 8 Bit | 98 | 808 |
| Boss Breaker | 168 | CHIP |

<p align="center">
  <img src="docs/screenshots/trk.png" alt="Tracker" width="384"> <img src="docs/screenshots/ins.png" alt="Instrument editor" width="384"><br>
  <img src="docs/screenshots/mix.png" alt="Mixer with level meters" width="384"> <img src="docs/screenshots/song.png" alt="Song editor" width="384">
</p>

## Games

The GAME tab has three games. Your song keeps playing, and its drums bring the enemies. Best scores are saved.

<p align="center">
  <img src="docs/screenshots/shooter.png" alt="Bottle Shooter" width="384"> <img src="docs/screenshots/racer.png" alt="Bottle Racer in Mode 7" width="384"><br>
  <img src="docs/screenshots/arena.png" alt="Bottle Arena on a standard cartridge" width="384"> <img src="docs/screenshots/arena_fx.png" alt="Bottle Arena with Super FX" width="384"><br>
  <sub>Bottle Arena: standard ROM on the left, Super FX on the right</sub>
</p>

| Game | What it is | Controls |
|---|---|---|
| Bottle Shooter | Bottles fall to your beat. Shoot them before they land | Left / right move, A fire |
| Bottle Racer | A Mode 7 race on three circuits. Dodge bottles, pass cars and speakers, reach each checkpoint in time | Left / right steer, A gas, B brake |
| Bottle Arena | A first-person arena. Bottles come out of the speakers with your drums and jump forward on every beat | Up / down walk, left / right turn, L / R sidestep, A fire |

In Bottle Arena, a shot on the beat scores double, the gold bottle is worth 100 and the light blue one gives back 20 health. Every 8 bottles a new wave starts.

Start turns the music on or off, and Select + left / right leaves the game.

### Two ROMs

They are the same program. Only the way Bottle Arena draws its walls changes.

| | `bottlebeats.sfc` | `bottlebeats_fx.sfc` |
|---|---|---|
| Walls | 64 columns, blocks of 4 x 2.5 pixels | 112 columns, blocks of 2 x 1 pixels |
| View | 256 x 160 | 224 x 128 |
| Images per second (60 Hz) | about 20 | 15 to 20 |
| Main processor | 3.58 MHz | 2.68 MHz. Bottle Racer can skip a few frames |
| Cartridge | Any LoROM board of 1 MB | Needs the Super FX chip |

## Controls

**Everywhere**

| Button | Action |
|---|---|
| Start | Play / stop |
| Select + left / right | Change tab |
| Select + up / down | Tempo |
| Select + L / R | Kit: 909, 808 or CHIP |
| Select | Switch between SONG and LOOP (the pattern on screen) |

**SEQ and TRK**

| Button | Action |
|---|---|
| D-pad | Move the cursor |
| A | Add or remove a step. On a TRK effect, clear it |
| X | Accent on drums, note OFF on bass and synths |
| B + D-pad | Note: up / down by semitone, left / right by octave. In TRK, it edits the field under the cursor |
| Y + up / down | Instrument, 0 to 7 |
| Y + A, Y + X | Copy, paste pattern |
| L / R | Previous / next pattern (A1 to D8) |
| Select + A | Mute the track |

**Other tabs**

| Tab | Controls |
|---|---|
| INS | L / R instrument, up / down parameter, left / right value, A listen (while stopped) |
| MIX | Up / down track, left / right volume, L / R pan, X echo, A mute, Y solo. Below: echo volume, repeat and time |
| SONG | Left / right changes tempo, swing, pattern length and song length. In the list: B + D-pad pattern, A insert, X delete, Start plays from the cursor |
| DEMO | A twice loads a demo, or saves and loads slots 1 and 2. **Loading replaces the current song** |

909 and 808 share one bank of instruments, and CHIP has its own.

**Effects** (letter and two hex digits)

| Effect | What it does |
|---|---|
| Axy | Arpeggio: note, +x, +y semitones |
| Sxx | Slide to this note without a new attack |
| Vxy | Vibrato: speed x, depth y |
| Rxx | Repeat the note every xx × 16 ms |
| Pxx | Probability, 00 to 0F |
| Dxx | Tone of this step: brightness, or pulse width |
| Nxx | Random note from a minor pentatonic |
| Cxx | Cut the note after xx × 16 ms |

## Running it

Open `build/bottlebeats.sfc` in an emulator. It is tested in Mesen 2, as an NTSC and a PAL console.
It has **not been tested on a real console yet**.

ROM format: LoROM, 1 MB, 32 KB battery-backed RAM. The Super FX version uses 64 KB of RAM.

## Building

Needs Python 3 and numpy. The 65816, SPC700 and Super FX assemblers are included.

```
pip install -r requirements.txt
python tools/build.py
python tools/build.py fx
```

- `src/main.s` and `src/tabs.s`: interface and sequencer (65816). `src/driver.s`: sound engine (SPC700)
- `src/game.s`, `src/race.s` and `src/arena.s`: the games. `src/fx.s` and `src/arena.gsu`: the Super FX renderer
- `tools/art.py` and `tools/arena.py`: graphics and maps of the games
- `tools/songs.py`: songs, as text. `tools/kits.py`: kits, waves and instruments. `tools/gfx.py`: graphics
- `tools/asm.py` and `tools/gsu.py`: assemblers. `tools/brr.py`: sample encoder

Tests run the ROM inside Mesen. Set `MESEN` to the path of `Mesen.exe`, `REGION=Pal` to test at 50 Hz and `ROM=fx` to test the Super FX version.

```
python tests/test_ui.py
python tests/test_audio.py 0
python tests/test_game.py
```

In `test_audio.py`, the number picks the demo, 0 to 7. A second number changes the kit: 0 for 909, 1 for 808 and 2 for CHIP.

## License

[MIT](LICENSE) · © Danubio Rodriguez

---

## Español

Secuenciador por pasos para Super Nintendo, con kits 909, 808 y chiptune estilo NES, y tres juegos que siguen tu canción. Basado en Bottle Beats mini y Bottle Beats NES.

- 8 filas de batería, bajo y 2 synths, 16 pasos, 32 patrones y canciones de hasta 128 posiciones
- Tres kits siempre cargados, así cambiar de kit no corta la música: **909** y **808** (samples de Bottle Beats mini) y **CHIP** (ondas y ruido al estilo de la NES)
- Con 909 y 808, los synths son de sierra y cuadrada con barrido de filtro, hecho con 8 versiones de cada onda
- Siete pestañas: grilla, tracker con 8 efectos, editor de instrumentos, mixer con vúmetros, editor de canción, demos y juegos
- Volumen, paneo, mute, solo y eco por hardware en cada pista
- 40 a 250 BPM con swing. El chip de sonido lleva su propio reloj: el tempo es igual a 50 y 60 Hz
- La canción se guarda sola en la RAM con batería, y hay dos lugares más para guardar otras
- 8 canciones demo
- Tres juegos que siguen la canción que suena

### Juegos

Están en la pestaña GAME. Tu canción sigue sonando y su batería trae a los enemigos. Los récords quedan guardados.

| Juego | De qué se trata | Controles |
|---|---|---|
| Bottle Shooter | Las botellas caen a tu ritmo. Hay que romperlas antes de que lleguen abajo | Izquierda / derecha mover, A tirar |
| Bottle Racer | Carrera en Modo 7 con tres circuitos. Esquiva botellas, pasa autos y parlantes y llega a tiempo a cada control | Izquierda / derecha doblar, A acelerar, B frenar |
| Bottle Arena | Arena en primera persona. Las botellas salen de los parlantes con tu batería y avanzan de golpe en cada negra | Arriba / abajo caminar, izquierda / derecha girar, L / R paso al costado, A tirar |

En Bottle Arena, un tiro justo en la negra vale doble, la botella dorada da 100 puntos y la celeste devuelve 20 de energía. Cada 8 botellas empieza otra ronda.

Start prende o apaga la música, y Select + izquierda / derecha sale del juego.

**Dos ROM:** son el mismo programa y solo cambia cómo se dibujan las paredes de Bottle Arena.

| | `bottlebeats.sfc` | `bottlebeats_fx.sfc` |
|---|---|---|
| Paredes | 64 columnas, bloques de 4 x 2,5 píxeles | 112 columnas, bloques de 2 x 1 píxeles |
| Vista | 256 x 160 | 224 x 128 |
| Imágenes por segundo (60 Hz) | unas 20 | 15 a 20 |
| Procesador principal | 3,58 MHz | 2,68 MHz. Bottle Racer puede saltear algún cuadro |
| Cartucho | Cualquier placa LoROM de 1 MB | Necesita el chip Super FX |

### Controles

**En todas las pestañas**

| Botón | Acción |
|---|---|
| Start | Play / stop |
| Select + izquierda / derecha | Cambiar de pestaña |
| Select + arriba / abajo | Tempo |
| Select + L / R | Kit: 909, 808 o CHIP |
| Select | Cambiar entre SONG y LOOP (el patrón a la vista) |

**SEQ y TRK**

| Botón | Acción |
|---|---|
| Cruceta | Mover el cursor |
| A | Poner o quitar un paso. Sobre un efecto de TRK, lo borra |
| X | Acento en la batería, nota OFF en bajo y synths |
| B + cruceta | Nota: arriba / abajo por semitono, izquierda / derecha por octava. En TRK edita el campo del cursor |
| Y + arriba / abajo | Instrumento, 0 a 7 |
| Y + A, Y + X | Copiar, pegar patrón |
| L / R | Patrón anterior / siguiente (A1 a D8) |
| Select + A | Silenciar la pista |

**Las demás pestañas**

| Pestaña | Controles |
|---|---|
| INS | L / R instrumento, arriba / abajo parámetro, izquierda / derecha valor, A escuchar (con la música parada) |
| MIX | Arriba / abajo pista, izquierda / derecha volumen, L / R paneo, X eco, A mute, Y solo. Abajo: volumen, repetición y tiempo del eco |
| SONG | Izquierda / derecha cambia tempo, swing, largo del patrón y de la canción. En la lista: B + cruceta patrón, A insertar, X borrar, Start toca desde el cursor |
| DEMO | A dos veces carga una demo, o guarda y carga los lugares 1 y 2. **Cargar reemplaza la canción actual** |

909 y 808 comparten un banco de instrumentos, y CHIP tiene el suyo.

**Efectos** (letra y dos cifras hexadecimales): **A** arpegio, **S** deslizar a la nota, **V** vibrato, **R** repetir, **P** probabilidad, **D** timbre del paso, **N** nota al azar, **C** cortar.

### Probar y compilar

Abre `build/bottlebeats.sfc` en un emulador. Está probado en Mesen 2, como consola NTSC y PAL. **Todavía no se probó en una consola real.**

Para compilar hacen falta Python 3 y numpy: `pip install -r requirements.txt` y `python tools/build.py` (con `fx` al final, la versión Super FX). Los ensambladores de 65816, SPC700 y Super FX están incluidos.

Licencia [MIT](LICENSE) · © Danubio Rodriguez
