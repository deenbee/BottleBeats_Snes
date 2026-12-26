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

**Work in progress: stage 1.** Audio engine, SEQ grid and one demo song.

## Features

- 8 drum rows, bass and 2 synths, 16 steps, 32 patterns, song mode
- Three kits, always loaded, so switching never stops the music:
  - **909** and **808**: samples from Bottle Beats mini
  - **CHIP**: noise, triangle and pulse waves in the style of the NES
- 909 and 808 use saw and square synths with a resonant filter sweep, built from 8 versions of each wave
- Stereo, and the console's hardware echo
- 40 to 250 BPM with swing. The sound chip keeps its own time, so the tempo is the same at 50 and 60 Hz
- The song is saved automatically in battery-backed RAM

## Controls

| Button | Action |
|---|---|
| D-pad | Move the cursor |
| A | Add or remove a step |
| X | Accent on drums, note OFF on bass and synths |
| B + up / down | Note, by semitone |
| B + left / right | Note, by octave |
| Y + up / down | Instrument, 0 to 7 |
| L / R | Previous / next pattern (A1 to D8). In LOOP mode it starts when the current one ends |
| Start | Play / stop |
| Select | Switch between SONG and LOOP |
| Select + L / R | Kit: 909, 808 or CHIP |
| Select + up / down | Tempo |
| Select + left / right | Swing |
| Select + A | Mute the row |
| Select + Start, held 1.5 seconds | Reload the demo. **It replaces your song** |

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

- `src/main.s`: interface and sequencer (65816). `src/driver.s`: sound engine (SPC700)
- `tools/songs.py`: songs, as text. `tools/kits.py`: kits, waves and instruments. `tools/gfx.py`: graphics
- `tools/asm.py`: assemblers. `tools/brr.py`: sample encoder

Tests run the ROM inside Mesen. Set `MESEN` to the path of `Mesen.exe`, and `REGION=Pal` to test at 50 Hz.

```
python tests/test_ui.py
python tests/test_audio.py 0
```

The number picks the kit: 0 for 909, 1 for 808 and 2 for CHIP.

## Next

- Tracker, instrument editor, mixer with pan and echo, song editor and the 8 demos
- Bottle Shooter, and Bottle Racer in Mode 7

## License

[MIT](LICENSE) · © Danubio Rodriguez

---

## Español

Secuenciador por pasos para Super Nintendo, con kits 909, 808 y chiptune estilo NES. Basado en Bottle Beats mini y Bottle Beats NES.

**En desarrollo: etapa 1.** Motor de audio, grilla SEQ y una canción demo.

- 8 filas de batería, bajo y 2 synths, 16 pasos, 32 patrones y modo canción
- Tres kits siempre cargados, así cambiar de kit no corta la música: **909** y **808** (samples de Bottle Beats mini) y **CHIP** (ondas y ruido al estilo de la NES)
- Con 909 y 808, los synths son de sierra y cuadrada con barrido de filtro, hecho con 8 versiones de cada onda
- Estéreo, y el eco por hardware de la consola
- 40 a 250 BPM con swing. El chip de sonido lleva su propio reloj: el tempo es igual a 50 y 60 Hz
- La canción se guarda sola en la RAM con batería

### Controles

| Botón | Acción |
|---|---|
| Cruceta | Mover el cursor |
| A | Poner o quitar un paso |
| X | Acento en la batería, nota OFF en bajo y synths |
| B + arriba / abajo | Nota, por semitono |
| B + izquierda / derecha | Nota, por octava |
| Y + arriba / abajo | Instrumento, 0 a 7 |
| L / R | Patrón anterior / siguiente (A1 a D8). En modo LOOP entra al terminar el actual |
| Start | Play / stop |
| Select | Cambiar entre SONG y LOOP |
| Select + L / R | Kit: 909, 808 o CHIP |
| Select + arriba / abajo | Tempo |
| Select + izquierda / derecha | Swing |
| Select + A | Silenciar la fila |
| Select + Start, mantener 1,5 segundos | Recargar la demo. **Reemplaza tu canción** |

### Probar y compilar

Abre `build/bottlebeats.sfc` en un emulador. Está probado en Mesen 2, como consola NTSC y PAL. **Todavía no se probó en una consola real.**

Para compilar hacen falta Python 3 y numpy: `pip install -r requirements.txt` y `python tools/build.py`. Los ensambladores de 65816 y SPC700 están incluidos.

### Lo que sigue

- Tracker, editor de instrumentos, mixer con paneo y eco, editor de canción y las 8 demos
- Bottle Shooter, y Bottle Racer en Modo 7

Licencia [MIT](LICENSE) · © Danubio Rodriguez
