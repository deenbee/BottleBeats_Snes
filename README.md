<h1 align="center">Bottle Beats SNES</h1>

<p align="center">
  A step sequencer that runs on the Super Nintendo, with 909, 808 and NES-style chiptune kits.<br>
  Based on <a href="https://github.com/deenbee/BottleBeats">Bottle Beats mini</a> (PC) and <a href="https://github.com/deenbee/BottleBeats_Nes">Bottle Beats NES</a>.
</p>

<p align="center">
  <a href="https://github.com/deenbee/BottleBeats_Snes/raw/main/build/bottlebeats.sfc"><b>⬇ Download the ROM</b></a> ·
  <a href="#español">Español</a>
</p>

<p align="center"><img src="docs/screenshots/seq.png" alt="SEQ grid playing the Techno demo" width="512"></p>

**Work in progress: stage 2 of 3.** The groovebox is complete. The two games come next.

## Features

- 8 drum rows, bass and 2 synths, 16 steps, 32 patterns, songs of up to 128 positions
- Three kits, always loaded, so switching never stops the music:
  - **909** and **808**: samples from Bottle Beats mini
  - **CHIP**: noise, triangle and pulse waves in the style of the NES
- 909 and 808 use saw and square synths with a resonant filter sweep, built from 8 versions of each wave
- Six tabs: step grid, tracker with 8 effects, instrument editor, mixer with level meters, song editor and demos
- Volume, pan, mute, solo and hardware echo for each track
- 40 to 250 BPM with swing. The sound chip keeps its own time, so the tempo is the same at 50 and 60 Hz
- The song is saved automatically in battery-backed RAM, with two extra slots to keep songs
- 8 demo songs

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

ROM format: LoROM, 256 KB, 32 KB battery-backed RAM.

## Building

Needs Python 3 and numpy. The 65816 and SPC700 assemblers are included.

```
pip install -r requirements.txt
python tools/build.py
```

- `src/main.s` and `src/tabs.s`: interface and sequencer (65816). `src/driver.s`: sound engine (SPC700)
- `tools/songs.py`: songs, as text. `tools/kits.py`: kits, waves and instruments. `tools/gfx.py`: graphics
- `tools/asm.py`: assemblers. `tools/brr.py`: sample encoder

Tests run the ROM inside Mesen. Set `MESEN` to the path of `Mesen.exe`, and `REGION=Pal` to test at 50 Hz.

```
python tests/test_ui.py
python tests/test_audio.py 0
```

The number picks the demo, 0 to 7. A second number changes the kit: 0 for 909, 1 for 808 and 2 for CHIP.

## Next

- Bottle Shooter, and Bottle Racer in Mode 7

## License

[MIT](LICENSE) · © Danubio Rodriguez

---

## Español

Secuenciador por pasos para Super Nintendo, con kits 909, 808 y chiptune estilo NES. Basado en Bottle Beats mini y Bottle Beats NES.

**En desarrollo: etapa 2 de 3.** El groovebox está completo. Siguen los dos juegos.

- 8 filas de batería, bajo y 2 synths, 16 pasos, 32 patrones y canciones de hasta 128 posiciones
- Tres kits siempre cargados, así cambiar de kit no corta la música: **909** y **808** (samples de Bottle Beats mini) y **CHIP** (ondas y ruido al estilo de la NES)
- Con 909 y 808, los synths son de sierra y cuadrada con barrido de filtro, hecho con 8 versiones de cada onda
- Seis pestañas: grilla, tracker con 8 efectos, editor de instrumentos, mixer con vúmetros, editor de canción y demos
- Volumen, paneo, mute, solo y eco por hardware en cada pista
- 40 a 250 BPM con swing. El chip de sonido lleva su propio reloj: el tempo es igual a 50 y 60 Hz
- La canción se guarda sola en la RAM con batería, y hay dos lugares más para guardar otras
- 8 canciones demo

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

Para compilar hacen falta Python 3 y numpy: `pip install -r requirements.txt` y `python tools/build.py`. Los ensambladores de 65816 y SPC700 están incluidos.

### Lo que sigue

- Bottle Shooter, y Bottle Racer en Modo 7

Licencia [MIT](LICENSE) · © Danubio Rodriguez
