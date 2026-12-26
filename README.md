<h1 align="center">Bottle Beats SNES</h1>

<p align="center">
  A step sequencer that runs on the Super Nintendo, with 909, 808 and NES-style chiptune kits, a drum synth, and two games that follow your song.<br>
  Based on <a href="https://github.com/deenbee/BottleBeats">Bottle Beats mini</a> (PC) and <a href="https://github.com/deenbee/BottleBeats_Nes">Bottle Beats NES</a>.
</p>

<p align="center">
  <a href="https://github.com/deenbee/BottleBeats_Snes/raw/main/build/bottlebeats.sfc"><b>⬇ Download the ROM</b></a> ·
  <a href="#español">Español</a>
</p>

<p align="center">
  <img src="docs/screenshots/splash.png" alt="Start screen: a bottle pouring colored pads" width="384"> <img src="docs/screenshots/seq.png" alt="SEQ grid playing the Techno demo" width="384">
</p>

## Features

- 8 drum rows, bass and 2 synths, 16 steps, 32 patterns, songs of up to 128 positions
- Four kits, always loaded, so switching never stops the music:
  - **909** and **808**: samples from Bottle Beats mini
  - **CHIP**: noise, triangle and pulse waves in the style of the NES
  - **SYN**: a drum synth with 8 banks of 8 presets, all editable and saved with the song
- 909 and 808 use saw and square synths with a resonant filter sweep, built from 8 versions of each wave
- Seven tabs: step grid, tracker with 8 effects, instrument and drum synth editor with knobs and faders, mixer with level meters and FX box, song editor, demos and games
- Volume, pan, mute, solo and hardware echo for each track
- 40 to 250 BPM with swing. The sound chip keeps its own time, so the tempo is the same at 50 and 60 Hz
- The song is saved automatically in battery-backed RAM, with two extra slots to keep songs
- 18 demo songs
- Two games driven by the song that is playing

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
| Glass Trap | 140 | SYN: DEEP |
| Dub Cellar | 142 | SYN: ANALOG |
| Neon Bottle | 106 | SYN: PUNCH |
| Robot Bar | 126 | SYN: ELECTRO |
| Perreo Glass | 94 | SYN: LATIN |
| Candombe Beat | 112 | SYN: LATIN |
| Sky Bottle | 138 | SYN: PUNCH |
| Metal Forge | 124 | SYN: METAL |
| Coin Rush | 160 | SYN: ARCADE |
| Orbit | 96 | SYN: SPACE |

<p align="center">
  <img src="docs/screenshots/trk.png" alt="Tracker" width="384"> <img src="docs/screenshots/ins.png" alt="Instrument editor" width="384"><br>
  <img src="docs/screenshots/drums.png" alt="Drum synth editor" width="384"> <img src="docs/screenshots/demo.png" alt="Demo list" width="384"><br>
  <img src="docs/screenshots/mix.png" alt="Mixer with level meters" width="384"> <img src="docs/screenshots/song.png" alt="Song editor" width="384">
</p>

## Drum synth

Choose the SYN kit with Select + L / R and open the INS tab. After instruments 0 to 7, L / R goes through the 8 drum rows.

- **BANK** loads all 8 sounds, **SOUND** only the one on screen. An asterisk means you edited it
- Banks: ANALOG, PUNCH, ELECTRO, DEEP, LATIN, METAL, ARCADE and SPACE
- Each sound mixes a tone (wave, tune, pitch sweep, decay, level) and a noise (type, color, decay, level, and BURST for claps)

## FX box

It is below the tracks in MIX. The SNES has one hardware echo, shared by the tracks with ECHO on.

- Presets: DRY, ROOM, HALL, PLATE, SPRING, SLAP, ECHO and DUB
- Knobs: level, repeats, time and tone (normal, warm, dark, bright)

## Games

The GAME tab has two games. Your song keeps playing, and its drums bring the enemies. Best scores are saved.

<p align="center">
  <img src="docs/screenshots/shooter.png" alt="Bottle Shooter" width="384"> <img src="docs/screenshots/racer.png" alt="Bottle Racer in Mode 7" width="384">
</p>

| Game | What it is | Controls |
|---|---|---|
| Bottle Shooter | Bottles fall to your beat. Shoot them before they land | Left / right move, A fire |
| Bottle Racer | A Mode 7 race on three circuits. Dodge bottles, pass cars and speakers, reach each checkpoint in time | Left / right steer, A gas, B brake |

Start turns the music on or off, and Select + left / right leaves the game.

## Controls

**Everywhere**

| Button | Action |
|---|---|
| Start | Play / stop |
| Select + left / right | Change tab |
| Select + up / down | Tempo |
| Select + L / R | Kit: 909, 808, CHIP or SYN |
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
| INS | L / R instrument or drum, D-pad moves between controls, B + D-pad turns them, A listen (while stopped). BANK and SOUND change with left / right |
| MIX | Up / down track, left / right volume, L / R pan, X echo, A mute, Y solo. In the FX box: left / right control, B + D-pad turns it |
| SONG | Left / right changes tempo, swing, pattern length and song length. In the list: B + D-pad pattern, A insert, X delete, Start plays from the cursor |
| DEMO | A twice loads a demo. Left / right opens the other page, to save and load slots 1 and 2. **Loading replaces the current song** |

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

ROM format: LoROM, 1 MB, 32 KB battery-backed RAM.

## Building

Needs Python 3 and numpy. The 65816 and SPC700 assemblers are included.

```
pip install -r requirements.txt
python tools/build.py
```

- `src/main.s` and `src/tabs.s`: interface and sequencer (65816). `src/driver.s`: sound engine (SPC700)
- `src/drum.s`: instrument and drum synth editors, and FX box. `src/splash.s`: start screen
- `src/game.s` and `src/race.s`: the games. `tools/art.py`: their graphics and maps
- `tools/songs.py` and `tools/songs_syn.py`: songs, as text. `tools/drums.py`: drum synth presets. `tools/kits.py`: kits, waves and instruments. `tools/gfx.py`, `tools/controls.py` and `tools/texture.py`: graphics
- `tools/splash_art.py` redraws the start screen (only needed to change it; uses Pillow and Arial Black)
- `tools/asm.py`: assemblers. `tools/brr.py`: sample encoder

Tests run the ROM inside Mesen. Set `MESEN` to the path of `Mesen.exe`, and `REGION=Pal` to test at 50 Hz.

```
python tests/test_ui.py
python tests/test_audio.py 0
python tests/test_game.py
python tests/test_drums.py
```

In `test_audio.py`, the number picks the demo, 0 to 17. A second number changes the kit: 0 for 909, 1 for 808, 2 for CHIP, and 3 to 10 for SYN with each bank.

## License

[MIT](LICENSE) · © Danubio Rodriguez

---

## Español

Secuenciador por pasos para Super Nintendo, con kits 909, 808 y chiptune estilo NES, un sinte de percusión, y dos juegos que siguen tu canción. Basado en Bottle Beats mini y Bottle Beats NES.

- 8 filas de batería, bajo y 2 synths, 16 pasos, 32 patrones y canciones de hasta 128 posiciones
- Cuatro kits siempre cargados, así cambiar de kit no corta la música: **909** y **808** (samples de Bottle Beats mini), **CHIP** (ondas y ruido al estilo de la NES) y **SYN** (sinte de percusión con 64 presets editables)
- Con 909 y 808, los synths son de sierra y cuadrada con barrido de filtro, hecho con 8 versiones de cada onda
- Siete pestañas: grilla, tracker con 8 efectos, editor de instrumentos y percusión con potes y faders, mixer con vúmetros y caja de FX, editor de canción, demos y juegos
- Volumen, paneo, mute, solo y eco por hardware en cada pista
- 40 a 250 BPM con swing. El chip de sonido lleva su propio reloj: el tempo es igual a 50 y 60 Hz
- La canción se guarda sola en la RAM con batería, y hay dos lugares más para guardar otras
- 18 canciones demo
- Dos juegos que siguen la canción que suena

### Sinte de percusión

Elige el kit SYN con Select + L / R y abre la pestaña INS. Después de los instrumentos 0 a 7, L / R recorre las 8 filas de batería.

- **BANK** carga los 8 sonidos y **SOUND** solo el que está a la vista. El asterisco avisa que lo editaste
- Bancos: ANALOG, PUNCH, ELECTRO, DEEP, LATIN, METAL, ARCADE y SPACE
- Cada sonido mezcla un tono (onda, afinación, barrido, caída, nivel) y un ruido (tipo, color, caída, nivel, y BURST para los claps)

### Caja de FX

Está debajo de las pistas, en MIX. La SNES tiene un solo eco por hardware, que comparten las pistas con ECHO prendido.

- Presets: DRY, ROOM, HALL, PLATE, SPRING, SLAP, ECHO y DUB
- Potes: nivel, repeticiones, tiempo y tono (normal, cálido, oscuro, brillante)

### Juegos

Están en la pestaña GAME. Tu canción sigue sonando y su batería trae a los enemigos. Los récords quedan guardados.

| Juego | De qué se trata | Controles |
|---|---|---|
| Bottle Shooter | Las botellas caen a tu ritmo. Hay que romperlas antes de que lleguen abajo | Izquierda / derecha mover, A tirar |
| Bottle Racer | Carrera en Modo 7 con tres circuitos. Esquiva botellas, pasa autos y parlantes y llega a tiempo a cada control | Izquierda / derecha doblar, A acelerar, B frenar |

Start prende o apaga la música, y Select + izquierda / derecha sale del juego.

### Controles

**En todas las pestañas**

| Botón | Acción |
|---|---|
| Start | Play / stop |
| Select + izquierda / derecha | Cambiar de pestaña |
| Select + arriba / abajo | Tempo |
| Select + L / R | Kit: 909, 808, CHIP o SYN |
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
| INS | L / R instrumento o batería, la cruceta pasa de un control a otro, B + cruceta lo gira, A escuchar (con la música parada). BANK y SOUND cambian con izquierda / derecha |
| MIX | Arriba / abajo pista, izquierda / derecha volumen, L / R paneo, X eco, A mute, Y solo. En la caja de FX: izquierda / derecha elige el control y B + cruceta lo gira |
| SONG | Izquierda / derecha cambia tempo, swing, largo del patrón y de la canción. En la lista: B + cruceta patrón, A insertar, X borrar, Start toca desde el cursor |
| DEMO | A dos veces carga una demo. Izquierda / derecha abre la otra página, para guardar y cargar los lugares 1 y 2. **Cargar reemplaza la canción actual** |

909 y 808 comparten un banco de instrumentos, y CHIP tiene el suyo.

**Efectos** (letra y dos cifras hexadecimales): **A** arpegio, **S** deslizar a la nota, **V** vibrato, **R** repetir, **P** probabilidad, **D** timbre del paso, **N** nota al azar, **C** cortar.

### Probar y compilar

Abre `build/bottlebeats.sfc` en un emulador. Está probado en Mesen 2, como consola NTSC y PAL. **Todavía no se probó en una consola real.**

Para compilar hacen falta Python 3 y numpy: `pip install -r requirements.txt` y `python tools/build.py`. Los ensambladores de 65816 y SPC700 están incluidos.

Licencia [MIT](LICENSE) · © Danubio Rodriguez
