> built 2026-12-23 20:49 UTC from c12eb3c (main) · tonal 0.0.29. Details: build_info.json

# index.html.md

# tonal

Tools for music analysis and generation: scales and MIDI notes, chords rendered to audio, and counterpoint on top of [music21](https://pypi.org/project/music21/).

```default
pip install tonal
```

## Quick example

Turn a scale name into MIDI note numbers:

```python
from tonal.notes import scale_midi_notes

scale_midi_notes("C major", midi_range=(60, 72))  # (60, 62, 64, 65, 67, 69, 71, 72)
```

The rest of this page goes module by module: [`notes`]() (scales and MIDI), [`chords`]() (chord names to a wav file), and [`counterpoint`]() (translating note streams within a scale).

## notes

The `notes` module provides tools for working with musical scales, notes, and MIDI data.

### Key Concepts

**Scale Quality**: The characteristic sound or “flavor” of a scale, determined by its specific pattern of intervals (semitones) from the root note. Examples include major, minor, pentatonic, blues, or whole-tone.

**Semitone Pattern**: A numerical representation of a musical scale, showing the precise distance in semitones (half-steps) of each note from the starting (root) note. For example, the semitone pattern for a major scale is `(0, 2, 4, 5, 7, 9, 11)`.

### Working with Scales and MIDI Notes

The `scale_midi_notes` function converts scale specifications into MIDI note numbers:

```python
from tonal.notes import scale_midi_notes

# Get all C major notes in the middle octave range
notes = scale_midi_notes("C major", midi_range=(60, 72))
print(notes)  # (60, 62, 64, 65, 67, 69, 71, 72)

# Minor pentatonic scale
notes = scale_midi_notes("A minor pentatonic", midi_range=(57, 70))
print(notes)  # (57, 60, 62, 64, 67, 69)

# If no root is specified, defaults to C
notes = scale_midi_notes("dorian", midi_range=(60, 72))
print(notes)  # (60, 62, 63, 65, 67, 69, 70, 72)
```

### Other Utilities

The module also provides:

- **`semitone_pattern(quality)`**: Get the semitone intervals for any scale quality
- **`scale_params(scale_string)`**: Parse scale strings into root note and quality components
- **Registration functions**: Dynamically add new scales, chords, and aliases:
  - `register_scale_quality()`, `register_chord_quality()`
  - `register_root_note()`, `register_scale_quality_alias()`
- **Listing functions**: Explore available musical elements:
  - `list_scale_qualities()`, `list_chord_qualities()`
  - `list_root_notes()`, `list_scale_quality_aliases()`

```python
from tonal.notes import semitone_pattern, scale_params, list_scale_qualities

# Get the interval pattern for blues scale
pattern = semitone_pattern("blues")
print(pattern)  # (0, 3, 5, 6, 7, 10)

# Parse a scale string
root, quality = scale_params("F# harmonic minor")
print(f"Root: {root}, Quality: {quality}")  # Root: F#, Quality: harmonic minor

# See all available scale qualities
qualities = list_scale_qualities()
print(f"Available scales: {len(qualities)} total")
```

## chords

```python
from tonal import chords_to_wav

chord_sequence = [
    ("Bdim", 120),
    ("Em11", 120),
    ("Amin9", 120),
    ("Dm7", 120),
    "G7",
    "Cmaj7",
]

wav_filepath = chords_to_wav(chord_sequence)
```

If you have [hum](https://pypi.org/project/hum/) you can use it to diplay (and hear)
the sound:

```python
from hum import Sound

Sound.from_file(wav_filepath).display()
```

![image](https://github.com/thorwhalen/sonification/assets/1906276/49e1002c-fbb6-47d8-b642-aaf46b218e0b)

Change the way the chords are played, and what the name (really, filepath) of the
midi and wav files produce are.

```python
from tonal.chords import play_arpeggio

Sound.from_file(
    chords_to_wav(chord_sequence, name="test_arpeggio", render_chord=play_arpeggio)
).display()
```

![image](https://github.com/thorwhalen/sonification/assets/1906276/0f046317-3965-4544-ae4b-288a0762ec4d)

## counterpoint

The `translate_in_scale` allows you to translate a sequence of notes, or multiple
tracks of notes by the given number of steps within the given scale.

```python
>>> from tonal.counterpoint import translate_in_scale
>>> from tonal.util import note_names, multi_note_names
>>> stream = translate_in_scale(['C4', 'E4', 'B3', 'C4'], -2, 'C')
>>> stream
<music21.stream.Stream ...>
>>> note_names(stream)
['A3', 'C4', 'G3', 'A3']

For multiple tracks:

>>> tracks = [['C4', 'E4', 'G4'], ['A4', 'C5', 'E5']]
>>> translated_tracks = translate_in_scale(tracks, -2, 'C')
>>> multi_note_names(translated_tracks)
[['A3', 'C4', 'E4'], ['F4', 'A4', 'C5']]

Using some other scales:

With a E major scale:

>>> tracks = [['E4', 'G#4', 'B4'], ['C#5', 'E5', 'G#5']]
>>> translated_tracks = translate_in_scale(tracks, 1, 'E')
>>> multi_note_names(translated_tracks)
[['F#4', 'A4', 'C#5'], ['D#5', 'F#5', 'A5']]

With a D flat major scale:

>>> tracks = [['Db4', 'F4', 'Ab4'], ['Bb4', 'Db5', 'F5']]
>>> translated_tracks = translate_in_scale(tracks, -3, 'Db')
>>> multi_note_names(translated_tracks)
[['A-3', 'C4', 'E-4'], ['F4', 'A-4', 'C5']]

Now let's use a different, "custom" scale, as well as demonstrate the use
of a partial function to get a translator with a fixed input scale:

>>> from functools import partial
>>> from music21.scale import HarmonicMinorScale
>>> translate = partial(
...     translate_in_scale, input_scale='A', scale_creator=HarmonicMinorScale
... )
>>> tracks = [['A4', 'C5', 'E5'], ['G#5', 'A5', 'C6']]
>>> translated_tracks = translate(tracks, 2)
>>> multi_note_names(translated_tracks)
[['C5', 'E5', 'G#5'], ['B5', 'C6', 'E6']]
```

Let’s make a four part cycling V-I progression.

```python
from tonal.counterpoint import translate_in_scale
from tonal.util import create_score_from_tracks, play_music21_object

motif = [
    "C4 C4".split(),
    "E4 E4".split(),
    "G4 F4".split(),
    "B4 A4".split(),
]

tracks = translate_in_scale(motif, range(7, -14, -1), "C")
score = create_score_from_tracks(tracks)
score.show()
play_music21_object(score)
```

![image](https://github.com/thorwhalen/tonal/assets/1906276/95f14372-e711-4fb5-8024-4692cd25956a)


# api.html.md

# API reference

| [`tonal`](_autosummary/tonal.html.md#module-tonal)   | Tools to generate music.   |
|-----------------------------------------------------------------------|----------------------------|


# _autosummary/tonal.html.md

# tonal

Tools to generate music.

The package namespace is lazy (PEP 562): the names below are imported from their
submodules on first access, so `import tonal.notes` does not pull in the heavy
dependencies (music21, mido) that `tonal.chords` and `tonal.util` need.

### Functions

| [`chords_to_wav`](_autosummary/tonal.html.md#tonal.chords_to_wav)([chord_sequence, name, ...])      | Generate a WAV file directly from a chord sequence.                                            |
|--------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------|
| [`chords_to_midi`](_autosummary/tonal.html.md#tonal.chords_to_midi)([chord_sequence, ...])           | Generate a MIDI file from a chord sequence.                                                    |
| [`convert`](_autosummary/tonal.html.md#tonal.convert)(src[, dest, src_format, ...])           | Convert between different music formats.                                                       |
| [`midi_to_wav`](_autosummary/tonal.html.md#tonal.midi_to_wav)(midi_file[, output_wav, soundfont]) | Synthesize audio from a MIDI file using FluidSynth.                                            |
| [`scale_midi_notes`](_autosummary/tonal.html.md#tonal.scale_midi_notes)([scale, midi_range, ...])      | Return a tuple of all MIDI note numbers in the given range that belong to the specified scale. |

### tonal.chords_to_midi(chord_sequence=[('Bdim', 120), ('Em11', 120), ('Amin9', 120), ('Dm7', 120), 'G7', 'Cmaj7'], \*, output_file=None, render_chord=<function play_simultaneously>, chord_definitions=<function chord_to_notes>)

Generate a MIDI file from a chord sequence.

* **Parameters:**
  * **chord_sequence** ([`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[`int`](https://docs.python.org/3/builtins/functions.html#int)]]]) – List of tuples containing chords and their duration.
  * **chord_definitions** ([`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)[[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)], [`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[`int`](https://docs.python.org/3/builtins/functions.html#int)]]) – Dictionary mapping chords to MIDI note patterns.
  * **output_file** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Name of the output MIDI file.
  * **render_chord** ([`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)[[[`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[`int`](https://docs.python.org/3/builtins/functions.html#int)], `any`, [`int`](https://docs.python.org/3/builtins/functions.html#int)], [`None`](https://docs.python.org/3/builtins/constants.html#None)]) – Function defining how the chords should be played.

### tonal.chords_to_wav(chord_sequence=[('Bdim', 120), ('Em11', 120), ('Amin9', 120), ('Dm7', 120), 'G7', 'Cmaj7'], name='audio_output', \*, chord_definitions=<function chord_to_notes>, soundfont='/home/runner/work/tonal/tonal/tonal/data/Caeds Small Trash GM v1.06.sf2', render_chord=<function play_simultaneously>)

Generate a WAV file directly from a chord sequence.

* **Parameters:**
  * **chord_sequence** ([`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[`int`](https://docs.python.org/3/builtins/functions.html#int)]]]) – List of tuples containing chords and their duration.
  * **name** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Base name for the output MIDI and WAV files.
  * **chord_definitions** ([`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)[[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)], [`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[`int`](https://docs.python.org/3/builtins/functions.html#int)]]) – Dictionary mapping chords to MIDI note patterns.
  * **soundfont** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Path to the SoundFont file.
  * **render_chord** ([`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)[[[`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[`int`](https://docs.python.org/3/builtins/functions.html#int)], `any`, [`int`](https://docs.python.org/3/builtins/functions.html#int)], [`None`](https://docs.python.org/3/builtins/constants.html#None)]) – Function defining how the chords should be played.

### tonal.convert(src, dest=None, `*`, src_format=None, dest_format=None, format_for_extension={'.jpeg': 'image', '.jpg': 'image', '.mid': 'midi', '.midi': 'midi', '.musicxml': 'musicxml', '.png': 'image', '.wav': 'wav', '.xml': 'musicxml'})

Convert between different music formats.

* **Parameters:**
  * **src** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`bytes`](https://docs.python.org/3/builtins/stdtypes.html#bytes)) – Source as a filepath or bytes data
  * **dest** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`None`](https://docs.python.org/3/builtins/constants.html#None)) – Destination filepath, format string, or None to return bytes
  * **src_format** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`None`](https://docs.python.org/3/builtins/constants.html#None)) – Source format, inferred from filepath extension if None
  * **dest_format** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`None`](https://docs.python.org/3/builtins/constants.html#None)) – Destination format, inferred from dest if None
  * **format_for_extension** – Mapping of file extensions to format names
* **Returns:**
  returns the destination filepath
  If dest is None or a format string or src is bytes: returns the converted bytes
* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`bytes`](https://docs.python.org/3/builtins/stdtypes.html#bytes)

### Examples

# File to file conversion
convert(‘my_score.musicxml’, ‘my_score.mid’)

### File to bytes with specified format

midi_bytes = convert(‘my_score.musicxml’, dest_format=’midi’)

### File to bytes using format string shorthand

midi_bytes = convert(‘my_score.musicxml’, ‘midi’)

### Bytes to file

convert(midi_bytes, ‘output.wav’, src_format=’midi’)

### Bytes to bytes

wav_bytes = convert(midi_bytes, src_format=’midi’, dest_format=’wav’)

### Bytes to bytes with format string shorthand

wav_bytes = convert(midi_bytes, ‘wav’, src_format=’midi’)

### tonal.midi_to_wav(midi_file, output_wav=None, `*`, soundfont='/home/runner/work/tonal/tonal/tonal/data/Caeds Small Trash GM v1.06.sf2')

Synthesize audio from a MIDI file using FluidSynth.

* **Parameters:**
  * **midi_file** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Name of the input MIDI file.
  * **output_wav** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Name of the output WAV file.
  * **soundfont** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Path to the SoundFont file.

### tonal.scale_midi_notes(scale='C major', midi_range=(0, 127), `*`, default_root='C')

Return a tuple of all MIDI note numbers in the given range that belong to the specified scale.

* **Parameters:**
  * **scale** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – The scale string, e.g., ‘C major’, ‘D# minor pentatonic’.
  * **midi_range** ([`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`int`](https://docs.python.org/3/builtins/functions.html#int), [`int`](https://docs.python.org/3/builtins/functions.html#int)]) – The (min, max) MIDI note numbers to include.
  * **default_root** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – The root note to use if not found in the scale string (default ‘C’).
* **Returns:**
  MIDI note numbers in the scale within the specified range.
* **Return type:**
  [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)

```pycon
>>> scale_midi_notes('E')
(1, 3, 4, 6, 8, 9, 11, 13, 15, 16, ...114, 116, 117, 119, 121, 123, 124, 126)
```

If it’s suprising that it starts at 1, because you were expecting ‘E’ (major)
to start with 4, remember that scale_midi_notes is designed to return all notes in the scale
within the MIDI range, not just the notes starting from the root note.
The first note in that range that is in E major is actually a C#, which the
midi note 1 is. You can control the range through:

```pycon
>>> scale_midi_notes('E', midi_range=(4, 30))
(4, 6, 8, 9, 11, 13, 15, 16, 18, 20, 21, 23, 25, 27, 28, 30)
```

You see that if no scale quality is specified, it defaults to ‘major’.
On the other hand, if no root note is specified, it defaults to ‘C’, or what ever
you tell `default_root` is should be.

```pycon
>>> assert (
...     scale_midi_notes('', midi_range=(60, 72))
...     == scale_midi_notes('C', midi_range=(60, 72))
...     == scale_midi_notes('major', midi_range=(60, 72))
...     == scale_midi_notes('C major', midi_range=(60, 72))
...     == (60, 62, 64, 65, 67, 69, 71, 72)
... )
```

```pycon
>>> scale_midi_notes('Db minor pentatonic', midi_range=(60, 72))
(61, 64, 66, 68, 71)
```

### Modules

| [`chords`](_autosummary/tonal.chords.html.md#module-tonal.chords)             | Tools for chords and chord progressions.   |
|-----------------------------------------------------------------------------------------|--------------------------------------------|
| [`converters`](_autosummary/tonal.converters.html.md#module-tonal.converters)     | Convert music into various formats.        |
| [`notes`](_autosummary/tonal.notes.html.md#module-tonal.notes)               | Notes, scales, and chords definitions.     |
| [`util`](_autosummary/tonal.util.html.md#module-tonal.util)                 | Utils for sonification.                    |
| [`counterpoint`](_autosummary/tonal.counterpoint.html.md#module-tonal.counterpoint) | Tools for counterpoint.                    |


# _autosummary/tonal.chords.html.md

# tonal.chords

Tools for chords and chord progressions.

### Functions

| [`chord_to_notes`](_autosummary/tonal.chords.html.md#tonal.chords.chord_to_notes)(chord)                            | Parse a chord string and return the corresponding sequence of MIDI note numbers.          |
|---------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------|
| [`chords_to_midi`](_autosummary/tonal.chords.html.md#tonal.chords.chords_to_midi)([chord_sequence, ...])            | Generate a MIDI file from a chord sequence.                                               |
| [`chords_to_wav`](_autosummary/tonal.chords.html.md#tonal.chords.chords_to_wav)([chord_sequence, name, ...])       | Generate a WAV file directly from a chord sequence.                                       |
| [`play_arpeggio`](_autosummary/tonal.chords.html.md#tonal.chords.play_arpeggio)(notes, track, duration, \*[, ...]) | Play `notes` one after the other, sharing `duration` ticks equally.                       |
| [`play_simultaneously`](_autosummary/tonal.chords.html.md#tonal.chords.play_simultaneously)(notes, track, duration, \*)  | Play all `notes` at once, releasing them together after `duration` ticks.                 |
| [`process_chord_sequence`](_autosummary/tonal.chords.html.md#tonal.chords.process_chord_sequence)(chord_sequence[, ...])    | Preprocess a chord sequence, to make sure to add time, etc.                               |
| [`register_chord_render`](_autosummary/tonal.chords.html.md#tonal.chords.register_chord_render)(chord_renderer[, name])    | Register a chord renderer (usable as a decorator) so it can be named in `chords_to_midi`. |
| [`resolve_chord_render`](_autosummary/tonal.chords.html.md#tonal.chords.resolve_chord_render)(chord_renderer)             | Return a chord renderer given its registered name, or the callable itself.                |

### tonal.chords.chord_to_notes(chord)

Parse a chord string and return the corresponding sequence of MIDI note numbers.

* **Parameters:**
  **chord** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – The chord string (e.g., ‘Cmaj7’).
* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`int`](https://docs.python.org/3/builtins/functions.html#int)]
* **Returns:**
  A sequence of MIDI note numbers representing the chord.

A root can be a letter or a solfege name. An upper-case letter followed by a known
quality is read as that letter, so `Do7` is D diminished 7 (iReal’s `o7`); write
`do7` or `C7` for the dominant seventh on C. With an alteration it is C again
(`Do7b9`, `Do7#11`), as no diminished chord is spelled like that.

```pycon
>>> chord_to_notes("Fadd9"), chord_to_notes("fa7")
([65, 69, 72, 79], [65, 69, 72, 75])
>>> chord_to_notes("Do7") == chord_to_notes("Ddim7"), chord_to_notes("do7") == chord_to_notes("C7")
(True, True)
```

### tonal.chords.chords_to_midi(chord_sequence=[('Bdim', 120), ('Em11', 120), ('Amin9', 120), ('Dm7', 120), 'G7', 'Cmaj7'], \*, output_file=None, render_chord=<function play_simultaneously>, chord_definitions=<function chord_to_notes>)

Generate a MIDI file from a chord sequence.

* **Parameters:**
  * **chord_sequence** ([`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[`int`](https://docs.python.org/3/builtins/functions.html#int)]]]) – List of tuples containing chords and their duration.
  * **chord_definitions** ([`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)[[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)], [`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[`int`](https://docs.python.org/3/builtins/functions.html#int)]]) – Dictionary mapping chords to MIDI note patterns.
  * **output_file** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Name of the output MIDI file.
  * **render_chord** ([`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)[[[`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[`int`](https://docs.python.org/3/builtins/functions.html#int)], `any`, [`int`](https://docs.python.org/3/builtins/functions.html#int)], [`None`](https://docs.python.org/3/builtins/constants.html#None)]) – Function defining how the chords should be played.

### tonal.chords.chords_to_wav(chord_sequence=[('Bdim', 120), ('Em11', 120), ('Amin9', 120), ('Dm7', 120), 'G7', 'Cmaj7'], name='audio_output', \*, chord_definitions=<function chord_to_notes>, soundfont='/home/runner/work/tonal/tonal/tonal/data/Caeds Small Trash GM v1.06.sf2', render_chord=<function play_simultaneously>)

Generate a WAV file directly from a chord sequence.

* **Parameters:**
  * **chord_sequence** ([`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[`int`](https://docs.python.org/3/builtins/functions.html#int)]]]) – List of tuples containing chords and their duration.
  * **name** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Base name for the output MIDI and WAV files.
  * **chord_definitions** ([`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)[[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)], [`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[`int`](https://docs.python.org/3/builtins/functions.html#int)]]) – Dictionary mapping chords to MIDI note patterns.
  * **soundfont** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Path to the SoundFont file.
  * **render_chord** ([`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)[[[`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[`int`](https://docs.python.org/3/builtins/functions.html#int)], `any`, [`int`](https://docs.python.org/3/builtins/functions.html#int)], [`None`](https://docs.python.org/3/builtins/constants.html#None)]) – Function defining how the chords should be played.

### tonal.chords.play_arpeggio(notes, track, duration, `*`, velocity=64)

Play `notes` one after the other, sharing `duration` ticks equally.

### tonal.chords.play_simultaneously(notes, track, duration, `*`, velocity=64)

Play all `notes` at once, releasing them together after `duration` ticks.

### tonal.chords.process_chord_sequence(chord_sequence, default_duration=960)

Preprocess a chord sequence, to make sure to add time, etc.

### tonal.chords.register_chord_render(chord_renderer, name=None)

Register a chord renderer (usable as a decorator) so it can be named in `chords_to_midi`.

### tonal.chords.resolve_chord_render(chord_renderer)

Return a chord renderer given its registered name, or the callable itself.

* **Return type:**
  [`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)[[[`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[`int`](https://docs.python.org/3/builtins/functions.html#int)], `any`, [`int`](https://docs.python.org/3/builtins/functions.html#int)], [`None`](https://docs.python.org/3/builtins/constants.html#None)]


# _autosummary/tonal.converters.html.md

# tonal.converters

Convert music into various formats.

### Functions

| [`convert`](_autosummary/tonal.converters.html.md#tonal.converters.convert)(src[, dest, src_format, ...])             | Convert between different music formats.                      |
|----------------------------------------------------------------------------------------------------|---------------------------------------------------------------|
| [`ensure_dest_filepath`](_autosummary/tonal.converters.html.md#tonal.converters.ensure_dest_filepath)(src, dest, \*[, ...])        | Ensure that a destination filepath is given.                  |
| [`format_of_filepath`](_autosummary/tonal.converters.html.md#tonal.converters.format_of_filepath)(filepath, \*[, ...])           | Return the format of a file.                                  |
| [`guess_format_from_bytes`](_autosummary/tonal.converters.html.md#tonal.converters.guess_format_from_bytes)(data)                     | Attempt to guess the format of a file from its bytes content. |
| [`image_to_musicxml`](_autosummary/tonal.converters.html.md#tonal.converters.image_to_musicxml)(image, \*[, enable_debug, ...]) | Convert and image of a music score into a musicxml file.      |
| [`midi_to_wav`](_autosummary/tonal.converters.html.md#tonal.converters.midi_to_wav)(midi_file[, output_wav, soundfont])   | Synthesize audio from a MIDI file using FluidSynth.           |
| [`musicxml_to_midi`](_autosummary/tonal.converters.html.md#tonal.converters.musicxml_to_midi)(musicxml_path[, midi_path])      | Convert a MusicXML file to MIDI.                              |
| [`replace_extension`](_autosummary/tonal.converters.html.md#tonal.converters.replace_extension)(src, dest_extension)            | Replace the extension of a filepath with a new one.           |

### tonal.converters.convert(src, dest=None, `*`, src_format=None, dest_format=None, format_for_extension={'.jpeg': 'image', '.jpg': 'image', '.mid': 'midi', '.midi': 'midi', '.musicxml': 'musicxml', '.png': 'image', '.wav': 'wav', '.xml': 'musicxml'})

Convert between different music formats.

* **Parameters:**
  * **src** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`bytes`](https://docs.python.org/3/builtins/stdtypes.html#bytes)) – Source as a filepath or bytes data
  * **dest** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`None`](https://docs.python.org/3/builtins/constants.html#None)) – Destination filepath, format string, or None to return bytes
  * **src_format** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`None`](https://docs.python.org/3/builtins/constants.html#None)) – Source format, inferred from filepath extension if None
  * **dest_format** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`None`](https://docs.python.org/3/builtins/constants.html#None)) – Destination format, inferred from dest if None
  * **format_for_extension** – Mapping of file extensions to format names
* **Returns:**
  returns the destination filepath
  If dest is None or a format string or src is bytes: returns the converted bytes
* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`bytes`](https://docs.python.org/3/builtins/stdtypes.html#bytes)

### Examples

# File to file conversion
convert(‘my_score.musicxml’, ‘my_score.mid’)

### File to bytes with specified format

midi_bytes = convert(‘my_score.musicxml’, dest_format=’midi’)

### File to bytes using format string shorthand

midi_bytes = convert(‘my_score.musicxml’, ‘midi’)

### Bytes to file

convert(midi_bytes, ‘output.wav’, src_format=’midi’)

### Bytes to bytes

wav_bytes = convert(midi_bytes, src_format=’midi’, dest_format=’wav’)

### Bytes to bytes with format string shorthand

wav_bytes = convert(midi_bytes, ‘wav’, src_format=’midi’)

### tonal.converters.ensure_dest_filepath(src, dest, `*`, dest_format=None, extension_for_format={'image': '.jpeg', 'midi': '.mid', 'musicxml': '.musicxml', 'wav': '.wav'})

Ensure that a destination filepath is given.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### tonal.converters.format_of_filepath(filepath, `*`, format_for_extension={'.jpeg': 'image', '.jpg': 'image', '.mid': 'midi', '.midi': 'midi', '.musicxml': 'musicxml', '.png': 'image', '.wav': 'wav', '.xml': 'musicxml'})

Return the format of a file.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### tonal.converters.guess_format_from_bytes(data)

Attempt to guess the format of a file from its bytes content.

* **Parameters:**
  **data** ([`bytes`](https://docs.python.org/3/builtins/stdtypes.html#bytes)) – The bytes data to analyze
* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`None`](https://docs.python.org/3/builtins/constants.html#None)
* **Returns:**
  The format string or None if the format couldn’t be determined

### tonal.converters.image_to_musicxml(image, `*`, enable_debug=False, enable_cache=False, remove_teaser_file=True)

Convert and image of a music score into a musicxml file.

### tonal.converters.midi_to_wav(midi_file, output_wav=None, `*`, soundfont='/home/runner/work/tonal/tonal/tonal/data/Caeds Small Trash GM v1.06.sf2')

Synthesize audio from a MIDI file using FluidSynth.

* **Parameters:**
  * **midi_file** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Name of the input MIDI file.
  * **output_wav** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Name of the output WAV file.
  * **soundfont** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Path to the SoundFont file.

### tonal.converters.musicxml_to_midi(musicxml_path, midi_path=None)

Convert a MusicXML file to MIDI.

### tonal.converters.replace_extension(src, dest_extension)

Replace the extension of a filepath with a new one.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)


# _autosummary/tonal.notes.html.md

# tonal.notes

Notes, scales, and chords definitions.

A few definitions:

* Scale Quality: The characteristic sound or “flavor” of a scale, determined by its
  specific pattern of intervals (semitones) from the root note.

Examples include major, minor, pentatonic, blues, or whole-tone.

* Chord Quality: The characteristic sound or “flavor” of a chord, determined by its
  specific combination of intervals (semitones) above its root note.

Common examples include major, minor, diminished, augmented, or dominant 7th.

* Semitone Pattern: A numerical representation of a musical scale or chord, showing
  the precise distance in semitones (half-steps) of each note from the starting (root)
  note. For example, the semitone pattern for a major scale is [0, 2, 4, 5, 7, 9, 11].

### Functions

| [`add_pattern_aliases`](_autosummary/tonal.notes.html.md#tonal.notes.add_pattern_aliases)(quality_extensions)        | Generate common textual aliases for quality-extension keys.                                                 |
|-------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------|
| [`canonical_quality_name`](_autosummary/tonal.notes.html.md#tonal.notes.canonical_quality_name)(quality)                | Return the canonical quality key from `scale_quality`.                                                      |
| [`list_chord_qualities`](_autosummary/tonal.notes.html.md#tonal.notes.list_chord_qualities)()                         | List all registered chord qualities.                                                                        |
| [`list_root_notes`](_autosummary/tonal.notes.html.md#tonal.notes.list_root_notes)()                              | List all registered root notes.                                                                             |
| [`list_scale_qualities`](_autosummary/tonal.notes.html.md#tonal.notes.list_scale_qualities)([include_aliases])        | List all registered scale qualities.                                                                        |
| [`list_scale_quality_aliases`](_autosummary/tonal.notes.html.md#tonal.notes.list_scale_quality_aliases)()                   | List all registered scale quality aliases.                                                                  |
| [`list_scales_string`](_autosummary/tonal.notes.html.md#tonal.notes.list_scales_string)()                           | Return a user-friendly help string describing scale syntax and valid values.                                |
| [`parse_note_name`](_autosummary/tonal.notes.html.md#tonal.notes.parse_note_name)(note_str)                      | Parse a note name prefix from a string.                                                                     |
| [`register_chord_quality`](_autosummary/tonal.notes.html.md#tonal.notes.register_chord_quality)(quality_name, ...)      | Register a new chord quality with its semitone pattern.                                                     |
| [`register_root_note`](_autosummary/tonal.notes.html.md#tonal.notes.register_root_note)(note_name, midi_value)      | Register a new root note with its MIDI value.                                                               |
| [`register_scale_quality`](_autosummary/tonal.notes.html.md#tonal.notes.register_scale_quality)(quality_name, ...)      | Register a new scale quality with its semitone pattern.                                                     |
| [`register_scale_quality_alias`](_autosummary/tonal.notes.html.md#tonal.notes.register_scale_quality_alias)(alias, ...)       | Register an alias for an existing scale quality.                                                            |
| [`scale_midi_notes`](_autosummary/tonal.notes.html.md#tonal.notes.scale_midi_notes)([scale, midi_range, ...])     | Return a tuple of all MIDI note numbers in the given range that belong to the specified scale.              |
| [`scale_params`](_autosummary/tonal.notes.html.md#tonal.notes.scale_params)(scale[, midi_notes])              | Parse a scale specification string and return (root_note, scale_quality).                                   |
| [`semitone_pattern`](_autosummary/tonal.notes.html.md#tonal.notes.semitone_pattern)(quality)                      | Get the semitone pattern for a given scale quality string.                                                  |
| [`validate_scale_aliases`](_autosummary/tonal.notes.html.md#tonal.notes.validate_scale_aliases)(scale_quality, ...)     | Validates that all values in the scale_aliases dictionary are valid keys in the scale_qualities dictionary. |
| [`validate_scale_semitone_pattern_uniquness`](_autosummary/tonal.notes.html.md#tonal.notes.validate_scale_semitone_pattern_uniquness)(...) | Validates that all scale qualities have unique semitone patterns.                                           |

### Exceptions

| [`IncorrectScaleSpecification`](_autosummary/tonal.notes.html.md#tonal.notes.IncorrectScaleSpecification)   | Raised when a scale string cannot be parsed/validated into root and quality.   |
|--------------------------------------------------------------------------------|--------------------------------------------------------------------------------|

### *exception* tonal.notes.IncorrectScaleSpecification

Bases: [`ValueError`](https://docs.python.org/3/builtins/exceptions.html#ValueError)

Raised when a scale string cannot be parsed/validated into root and quality.

### tonal.notes.add_pattern_aliases(quality_extensions)

Generate common textual aliases for quality-extension keys.

This is shared logic used by several modules (e.g. mapping maj->M, min->m).

```pycon
>>> d = {'maj7': (0, 4, 7, 11), 'min7': (0, 3, 7, 10)}
>>> dict(add_pattern_aliases(d))['M7']
(0, 4, 7, 11)
```

* **Return type:**
  [`Iterator`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Iterator)[[`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[`int`](https://docs.python.org/3/builtins/functions.html#int)]]]

### tonal.notes.canonical_quality_name(quality)

Return the canonical quality key from `scale_quality`.

Accepts aliases (including chains) and normalizes spaces to underscores.
Raises ValueError if no mapping exists.

### Examples

- “minor” -> “natural_minor”
- “bebop_dom” -> “bebop_dominant”
- “minor pentatonic” -> “minor_pentatonic”

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### tonal.notes.list_chord_qualities()

List all registered chord qualities.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[`int`](https://docs.python.org/3/builtins/functions.html#int)]]
* **Returns:**
  Dictionary mapping quality names to semitone patterns

```pycon
>>> qualities = list_chord_qualities()
>>> 'maj' in qualities
True
>>> qualities['maj']
(0, 4, 7)
```

### tonal.notes.list_root_notes()

List all registered root notes.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`int`](https://docs.python.org/3/builtins/functions.html#int)]
* **Returns:**
  Dictionary mapping note names to MIDI values

```pycon
>>> notes = list_root_notes()
>>> 'C' in notes
True
>>> notes['C']
60
```

### tonal.notes.list_scale_qualities(include_aliases=False)

List all registered scale qualities.

* **Parameters:**
  **include_aliases** ([`bool`](https://docs.python.org/3/builtins/functions.html#bool)) – If True, include aliases in the listing
* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[`int`](https://docs.python.org/3/builtins/functions.html#int)]]
* **Returns:**
  Dictionary mapping quality names to semitone patterns

```pycon
>>> qualities = list_scale_qualities()
>>> 'major' in qualities
True
>>> qualities['major']
(0, 2, 4, 5, 7, 9, 11)
```

### tonal.notes.list_scale_quality_aliases()

List all registered scale quality aliases.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]
* **Returns:**
  Dictionary mapping aliases to canonical names

```pycon
>>> aliases = list_scale_quality_aliases()
>>> 'maj' in aliases
True
>>> aliases['maj']
'major'
```

### tonal.notes.list_scales_string()

Return a user-friendly help string describing scale syntax and valid values.

Includes:

- Anatomy of a scale specification
- Valid roots
- Valid qualities (including aliases)

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### tonal.notes.parse_note_name(note_str)

Parse a note name prefix from a string.

```pycon
>>> parse_note_name('C#4')
'C#'
>>> parse_note_name('Eb')
'Eb'
```

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### tonal.notes.register_chord_quality(quality_name, semitone_pattern)

Register a new chord quality with its semitone pattern.

* **Parameters:**
  * **quality_name** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – The name of the chord quality
  * **semitone_pattern** ([`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[`int`](https://docs.python.org/3/builtins/functions.html#int)]) – Sequence of semitone intervals from root
* **Return type:**
  [`None`](https://docs.python.org/3/builtins/constants.html#None)

```pycon
>>> register_chord_quality('my_chord', (0, 4, 7, 10, 13))
>>> chord_quality['my_chord']
(0, 4, 7, 10, 13)
```

### tonal.notes.register_root_note(note_name, midi_value)

Register a new root note with its MIDI value.

* **Parameters:**
  * **note_name** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – The name of the note (e.g., ‘C’, ‘C#’, ‘Db’)
  * **midi_value** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – The MIDI note number (0-127)
* **Return type:**
  [`None`](https://docs.python.org/3/builtins/constants.html#None)

```pycon
>>> register_root_note('H', 71)  # German notation for B
>>> root_notes['H']
71
>>> del root_notes['H']  # leave the shared table as it was
```

### tonal.notes.register_scale_quality(quality_name, semitone_pattern)

Register a new scale quality with its semitone pattern.

* **Parameters:**
  * **quality_name** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – The name of the scale quality
  * **semitone_pattern** ([`Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence)[[`int`](https://docs.python.org/3/builtins/functions.html#int)]) – Sequence of semitone intervals from root
* **Return type:**
  [`None`](https://docs.python.org/3/builtins/constants.html#None)

```pycon
>>> register_scale_quality('custom_scale', (0, 2, 5, 7, 10))
>>> scale_quality['custom_scale']
(0, 2, 5, 7, 10)
```

### tonal.notes.register_scale_quality_alias(alias, canonical_name)

Register an alias for an existing scale quality.

* **Parameters:**
  * **alias** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – The alias name
  * **canonical_name** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – The existing scale quality name or alias
* **Return type:**
  [`None`](https://docs.python.org/3/builtins/constants.html#None)

```pycon
>>> register_scale_quality_alias('my_major', 'major')
>>> scale_quality_alias['my_major']
'major'
```

### tonal.notes.scale_midi_notes(scale='C major', midi_range=(0, 127), `*`, default_root='C')

Return a tuple of all MIDI note numbers in the given range that belong to the specified scale.

* **Parameters:**
  * **scale** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – The scale string, e.g., ‘C major’, ‘D# minor pentatonic’.
  * **midi_range** ([`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`int`](https://docs.python.org/3/builtins/functions.html#int), [`int`](https://docs.python.org/3/builtins/functions.html#int)]) – The (min, max) MIDI note numbers to include.
  * **default_root** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – The root note to use if not found in the scale string (default ‘C’).
* **Returns:**
  MIDI note numbers in the scale within the specified range.
* **Return type:**
  [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)

```pycon
>>> scale_midi_notes('E')
(1, 3, 4, 6, 8, 9, 11, 13, 15, 16, ...114, 116, 117, 119, 121, 123, 124, 126)
```

If it’s suprising that it starts at 1, because you were expecting ‘E’ (major)
to start with 4, remember that scale_midi_notes is designed to return all notes in the scale
within the MIDI range, not just the notes starting from the root note.
The first note in that range that is in E major is actually a C#, which the
midi note 1 is. You can control the range through:

```pycon
>>> scale_midi_notes('E', midi_range=(4, 30))
(4, 6, 8, 9, 11, 13, 15, 16, 18, 20, 21, 23, 25, 27, 28, 30)
```

You see that if no scale quality is specified, it defaults to ‘major’.
On the other hand, if no root note is specified, it defaults to ‘C’, or what ever
you tell `default_root` is should be.

```pycon
>>> assert (
...     scale_midi_notes('', midi_range=(60, 72))
...     == scale_midi_notes('C', midi_range=(60, 72))
...     == scale_midi_notes('major', midi_range=(60, 72))
...     == scale_midi_notes('C major', midi_range=(60, 72))
...     == (60, 62, 64, 65, 67, 69, 71, 72)
... )
```

```pycon
>>> scale_midi_notes('Db minor pentatonic', midi_range=(60, 72))
(61, 64, 66, 68, 71)
```

### tonal.notes.scale_params(scale, midi_notes=False)

Parse a scale specification string and return (root_note, scale_quality).
If midi_notes is True, returns (root_note_midi, semitone_pattern).
If midi_notes is False, returns (root_note_str, scale_quality_str).
The root_note can be an empty string (meaning default root).

```pycon
>>> scale_params('C major')
('C', 'major')
>>> scale_params('dorian')
('', 'dorian')
>>> scale_params('C')
('C', 'major')
>>> scale_params('C', midi_notes=True)
(60, (0, 2, 4, 5, 7, 9, 11))
>>> scale_params('dorian', midi_notes=True)
(None, (0, 2, 3, 5, 7, 9, 10))
```

### tonal.notes.semitone_pattern(quality)

Get the semitone pattern for a given scale quality string.
Looks in scale_quality, then in scale_quality_alias (using the alias to look in scale_quality).
Raises ValueError if not found.

```pycon
>>> semitone_pattern('major')
(0, 2, 4, 5, 7, 9, 11)
>>> semitone_pattern('maj')
(0, 2, 4, 5, 7, 9, 11)
>>> semitone_pattern('')
(0, 2, 4, 5, 7, 9, 11)
>>> semitone_pattern('dorian')
(0, 2, 3, 5, 7, 9, 10)
```

* **Return type:**
  [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)

### tonal.notes.validate_scale_aliases(scale_quality, scale_aliases)

Validates that all values in the scale_aliases dictionary are valid keys
in the scale_qualities dictionary.

* **Parameters:**
  * **scale_quality** ([`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)) – The dictionary of canonical scale qualities and patterns.
  * **scale_aliases** ([`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)) – The dictionary of scale aliases.
* **Returns:**
  True if all aliases are valid, False otherwise.
* **Return type:**
  [`bool`](https://docs.python.org/3/builtins/functions.html#bool)

### tonal.notes.validate_scale_semitone_pattern_uniquness(scale_quality)

Validates that all scale qualities have unique semitone patterns.

* **Return type:**
  [`bool`](https://docs.python.org/3/builtins/functions.html#bool)


# _autosummary/tonal.util.html.md

# tonal.util

Utils for sonification.

### Functions

| [`add_pattern_aliases`](_autosummary/tonal.util.html.md#tonal.util.add_pattern_aliases)(quality_extensions)           | Yield `(alias, value)` pairs for `maj`/`min`/`dim` keys, using `M`/`m`/`°`.              |
|----------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------|
| [`add_streams`](_autosummary/tonal.util.html.md#tonal.util.add_streams)(list_of_streams)                      | Concatenates multiple streams into a single stream.                                      |
| [`concatenate_streams`](_autosummary/tonal.util.html.md#tonal.util.concatenate_streams)(streams_list)                 | Concatenates corresponding streams from a list of lists of streams.                      |
| [`create_score_from_tracks`](_autosummary/tonal.util.html.md#tonal.util.create_score_from_tracks)(tracks)                  | Creates a music21 Score from a list of tracks (Stream objects).                          |
| [`delete_parts`](_autosummary/tonal.util.html.md#tonal.util.delete_parts)(part_idx, score_input, \*[, ...])    | Delete parts from a score based on the provided part indices.                            |
| [`ensure_iterable_of_notes`](_autosummary/tonal.util.html.md#tonal.util.ensure_iterable_of_notes)(notes[, str_to_note])    | Ensures the input is an iterable of Note objects.                                        |
| [`ensure_part_filter`](_autosummary/tonal.util.html.md#tonal.util.ensure_part_filter)(part_filter)                   | Turn an int, a container of indices, `None` or a callable into `f(index, part) -> bool`. |
| [`ensure_scale`](_autosummary/tonal.util.html.md#tonal.util.ensure_scale)(input_scale[, scale_creator])        | Ensures the input is a Scale object.                                                     |
| [`filter_parts`](_autosummary/tonal.util.html.md#tonal.util.filter_parts)(part_filter, score_input, \*[, ...]) | Filter parts from a score based on the provided filter function or part indices.         |
| [`get_scale_notes`](_autosummary/tonal.util.html.md#tonal.util.get_scale_notes)(input_note, input_scale)          | Returns the names of the pitches in the scale within one octave around the input note.   |
| [`identity_func`](_autosummary/tonal.util.html.md#tonal.util.identity_func)(x)                                  | Return `x` unchanged.                                                                    |
| [`is_existing_filepath`](_autosummary/tonal.util.html.md#tonal.util.is_existing_filepath)(obj)                         | Returns True if the input object is a string representing an existing file path.         |
| [`mk_score`](_autosummary/tonal.util.html.md#tonal.util.mk_score)(obj, \*\*kwargs)                         | Creates a music21 Score object from the input object.                                    |
| [`mk_stream`](_autosummary/tonal.util.html.md#tonal.util.mk_stream)(obj, \*\*kwargs)                        | Creates a music21 Stream object from the input object.                                   |
| [`multi_note_names`](_autosummary/tonal.util.html.md#tonal.util.multi_note_names)(tracks)                          | Returns the names of the notes in the input iterable.                                    |
| [`note_names`](_autosummary/tonal.util.html.md#tonal.util.note_names)(notes[, name_attr])                    | Returns the names of the notes in the input iterable.                                    |
| [`parse_note_name`](_autosummary/tonal.util.html.md#tonal.util.parse_note_name)(note_str)                         | The note-name part of `note_str` (`ValueError` if it does not parse).                    |
| [`play_music21_object`](_autosummary/tonal.util.html.md#tonal.util.play_music21_object)(music21_obj)                  | Plays a music21 object (Chord, Part, Stream, etc.) using the StreamPlayer.               |
| [`resolve_format_from_filepath`](_autosummary/tonal.util.html.md#tonal.util.resolve_format_from_filepath)(filepath)            | Resolves the format of a file from the file extension.                                   |
| [`string_to_note`](_autosummary/tonal.util.html.md#tonal.util.string_to_note)([note_or_notes, egress])           | Converts a string representation of a note to a music21 Note object.                     |

### tonal.util.add_pattern_aliases(quality_extensions)

Yield `(alias, value)` pairs for `maj`/`min`/`dim` keys, using `M`/`m`/`°`.

```pycon
>>> dict(add_pattern_aliases({"maj7": 1, "min": 2, "dim": 3, "sus": 4}))
{'M7': 1, 'm': 2, '°': 3}
```

### tonal.util.add_streams(list_of_streams)

Concatenates multiple streams into a single stream.

* **Parameters:**
  **list_of_streams** ([`Iterable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Iterable)[`Stream`]) – The list of streams to concatenate.
* **Returns:**
  A single stream containing all the concatenated streams.
* **Return type:**
  `Stream`

### Examples

```pycon
>>> s1 = Stream([Note('C4'), Note('E4'), Note('G4')])
>>> s2 = Stream([Note('A4'), Note('C5'), Note('E5')])
>>> result_stream = add_streams([s1, s2])
>>> note_names(result_stream)
['C4', 'E4', 'G4', 'A4', 'C5', 'E5']
```

### tonal.util.concatenate_streams(streams_list)

Concatenates corresponding streams from a list of lists of streams.

* **Parameters:**
  **streams_list** ([`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`Iterable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Iterable)[`Stream`]]) – The list of lists of streams to concatenate.
* **Returns:**
  A list of concatenated streams.
* **Return type:**
  [`Iterable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Iterable)[`Stream`]

### Examples

```pycon
>>> s11 = Stream([Note('C4'), Note('E4')])
>>> s12 = Stream([Note('G4')])
>>> s21 = Stream([Note('A4')])
>>> s22 = Stream([Note('C5'), Note('E5')])
>>> result_streams = concatenate_streams([[s11, s12], [s21, s22]])
>>> len(result_streams)
2
>>> note_names(result_streams[0])
['C4', 'E4', 'A4']
>>> note_names(result_streams[1])
['G4', 'C5', 'E5']
```

### tonal.util.create_score_from_tracks(tracks)

Creates a music21 Score from a list of tracks (Stream objects).

* **Parameters:**
  **tracks** ([`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[`Stream`]) – A list of Stream objects, each representing a track (voice).
* **Returns:**
  A Score object containing the tracks as separate parts.
* **Return type:**
  `Score`

### Examples

```pycon
>>> stream1 = Stream([Note('C4'), Note('E4'), Note('G4')])
>>> stream2 = Stream([Note('A4'), Note('C5'), Note('E5')])
>>> score = create_score_from_tracks([stream1, stream2])
>>> len(score.parts)
2
```

### tonal.util.delete_parts(part_idx, score_input, `*`, save_to_filepath=None)

Delete parts from a score based on the provided part indices.

* **Parameters:**
  * **part_idx** ([`Union`](https://docs.python.org/3/library/typing.html#typing.Union)[[`int`](https://docs.python.org/3/builtins/functions.html#int), [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`int`](https://docs.python.org/3/builtins/functions.html#int)]]) – Union[int, List[int]]
    An integer or a list of integers representing the indices of parts to be deleted.
  * **score_input** ([`Union`](https://docs.python.org/3/library/typing.html#typing.Union)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `Score`]) – Union[str, Score]
    The input score, either as a file path or a music21 Score instance.
  * **save_to_filepath** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – str
    The file path to save the modified score. Default is None.
* **Returns:**
  The score with specified parts deleted.
* **Return type:**
  `Score`

### Examples

```pycon
>>> score = mk_score([['C4'], ['D4'], ['E4']])
>>> modified_score = delete_parts([1], score)
>>> note_names(modified_score)
[['C4'], ['E4']]
>>> modified_score = delete_parts([0, 2], score)
>>> note_names(modified_score)
[['D4']]
```

### tonal.util.ensure_iterable_of_notes(notes, str_to_note=<class 'music21.note.Note'>)

Ensures the input is an iterable of Note objects.

* **Parameters:**
  **notes** ([`Union`](https://docs.python.org/3/library/typing.html#typing.Union)[`Stream`, [`Iterable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Iterable)[[`Union`](https://docs.python.org/3/library/typing.html#typing.Union)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `Note`]]]) – The input notes.
* **Returns:**
  A generator of Note objects.
* **Return type:**
  [`Generator`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Generator)[`Note`, [`None`](https://docs.python.org/3/builtins/constants.html#None), [`None`](https://docs.python.org/3/builtins/constants.html#None)]

### Examples

```pycon
>>> list(ensure_iterable_of_notes(['C4', 'E4', 'G4']))
[<music21.note.Note C>, <music21.note.Note E>, <music21.note.Note G>]
>>> s = Stream([Note('C4'), Note('E4'), Note('G4')])
>>> list(ensure_iterable_of_notes(s))
[<music21.note.Note C>, <music21.note.Note E>, <music21.note.Note G>]
```

### tonal.util.ensure_part_filter(part_filter)

Turn an int, a container of indices, `None` or a callable into `f(index, part) -> bool`.

* **Return type:**
  [`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)[[`Part`], [`bool`](https://docs.python.org/3/builtins/functions.html#bool)]

### tonal.util.ensure_scale(input_scale, scale_creator=<class 'music21.scale.MajorScale'>)

Ensures the input is a Scale object. Converts a string to a Scale using the provided scale creator.

* **Parameters:**
  * **input_scale** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | `Scale`) – The input scale.
  * **scale_creator** ([`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)[[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)], `Scale`]) – A function to create a Scale from a string.
* **Returns:**
  The corresponding Scale object.
* **Return type:**
  `Scale`
* **Raises:**
  [**AssertionError**](https://docs.python.org/3/builtins/exceptions.html#AssertionError) – If the input cannot be converted to a Scale.

### tonal.util.filter_parts(part_filter, score_input, `*`, save_to_filepath=None)

Filter parts from a score based on the provided filter function or part indices.

* **Parameters:**
  * **part_filter** ([`Union`](https://docs.python.org/3/library/typing.html#typing.Union)[[`int`](https://docs.python.org/3/builtins/functions.html#int), [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`int`](https://docs.python.org/3/builtins/functions.html#int)], [`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)[[`Part`], [`bool`](https://docs.python.org/3/builtins/functions.html#bool)], [`None`](https://docs.python.org/3/builtins/constants.html#None)]) – PartFilterSpec
    A function that takes a music21 Part object and returns a boolean value.
    If an integer or list of integers is provided, the function will filter in
    parts based on the indices.
  * **score_input** ([`Union`](https://docs.python.org/3/library/typing.html#typing.Union)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `Score`]) – Union[str, Score]
    The input score, either as a file path or a music21 Score instance.
  * **save_to_filepath** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – str
    The file path to save the modified score. Default is None.
* **Returns:**
  The score with the subset of parts that were filtered in.
* **Return type:**
  `Score`

```pycon
>>> s = mk_score([['C4'], ['D4'], ['E4']])
>>> # Test filtering by index
>>> filtered_score = filter_parts([0, 2], s)
>>> note_names(filtered_score)
[['C4'], ['E4']]
>>> # Test filtering by function
>>> filtered_score = filter_parts(lambda i, part: part.notes[0].name != 'D', s)
>>> note_names(filtered_score)
[['C4'], ['E4']]
>>> # Test no filtering (return all parts)
>>> filtered_score = filter_parts(None, s)
>>> note_names(filtered_score)
[['C4'], ['D4'], ['E4']]
```

### tonal.util.get_scale_notes(input_note, input_scale)

Returns the names of the pitches in the scale within one octave around the input note.

* **Parameters:**
  * **input_note** (`Note`) – The input note.
  * **input_scale** (`Scale`) – The scale in which to find the pitches.
* **Returns:**
  A list of pitch names within the scale.
* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

### tonal.util.identity_func(x)

Return `x` unchanged.

```pycon
>>> identity_func(3)
3
```

### tonal.util.is_existing_filepath(obj)

Returns True if the input object is a string representing an existing file path.

* **Return type:**
  [`bool`](https://docs.python.org/3/builtins/functions.html#bool)

### tonal.util.mk_score(obj, \*\*kwargs)

Creates a music21 Score object from the input object.

* **Parameters:**
  * **obj** ([`Union`](https://docs.python.org/3/library/typing.html#typing.Union)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `Score`]) – The input object.
  * **\*\*kwargs** – Additional keyword arguments to pass to the Score constructor.
* **Returns:**
  The corresponding Score object.
* **Return type:**
  `Score`

```pycon
>>> score = mk_score([['C4 B4'], ['E4'], ['G4']])
>>> score.show('text')
{0.0} <music21.stream.Part 0x...>
    {0.0} <music21.note.Note C>
    {1.0} <music21.note.Note B>
{2.0} <music21.stream.Part 0x...>
    {0.0} <music21.note.Note E>
{3.0} <music21.stream.Part 0x...>
    {0.0} <music21.note.Note G>
```

### tonal.util.mk_stream(obj, \*\*kwargs)

Creates a music21 Stream object from the input object.

* **Parameters:**
  * **obj** ([`Union`](https://docs.python.org/3/library/typing.html#typing.Union)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Iterable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Iterable)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)], [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[`Note`], `Stream`]) – The input object.
  * **\*\*kwargs** – Additional keyword arguments to pass to the Stream constructor.
* **Returns:**
  The corresponding Stream object.
* **Return type:**
  `Stream`

```pycon
>>> stream = mk_stream('C4 E4 G4')
>>> note_names(stream)
['C4', 'E4', 'G4']
```

### tonal.util.multi_note_names(tracks)

Returns the names of the notes in the input iterable.

* **Parameters:**
  **tracks** ([`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`Union`](https://docs.python.org/3/library/typing.html#typing.Union)[`Stream`, [`Iterable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Iterable)[[`Union`](https://docs.python.org/3/library/typing.html#typing.Union)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `Note`]]]]) – The input tracks.
* **Returns:**
  A list of lists of note names.
* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]]

### Examples

```pycon
>>> tracks = [['C4', 'E4', 'G4'], ['A4', 'C5', 'E5']]
>>> multi_note_names(tracks)
[['C4', 'E4', 'G4'], ['A4', 'C5', 'E5']]
>>> stream1 = Stream([Note('C4'), Note('E4'), Note('G4')])
>>> stream2 = Stream([Note('A4'), Note('C5'), Note('E5')])
>>> multi_note_names([stream1, stream2])
[['C4', 'E4', 'G4'], ['A4', 'C5', 'E5']]
```

### tonal.util.note_names(notes, name_attr='nameWithOctave')

Returns the names of the notes in the input iterable.

* **Parameters:**
  **notes** ([`Union`](https://docs.python.org/3/library/typing.html#typing.Union)[`Stream`, [`Iterable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Iterable)[[`Union`](https://docs.python.org/3/library/typing.html#typing.Union)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `Note`]]]) – The input notes.
* **Returns:**
  A list of note names.
* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

### Examples

```pycon
>>> note_names(['C4', 'E4', 'G4'])
['C4', 'E4', 'G4']
>>> s = Stream([Note('C4'), Note('E4'), Note('G4')])
>>> note_names(s)
['C4', 'E4', 'G4']
>>> score = mk_score([['C4', 'E4', 'G4'], ['A4', 'C5', 'E5']])
>>> note_names(score)
[['C4', 'E4', 'G4'], ['A4', 'C5', 'E5']]
```

#### SEE ALSO
multi_note_names

### tonal.util.parse_note_name(note_str)

The note-name part of `note_str` (`ValueError` if it does not parse).

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### tonal.util.play_music21_object(music21_obj)

Plays a music21 object (Chord, Part, Stream, etc.) using the StreamPlayer.

* **Parameters:**
  **music21_obj** – A music21 object (Chord, Part, Stream, etc.) to be played.

### tonal.util.resolve_format_from_filepath(filepath)

Resolves the format of a file from the file extension.

* **Parameters:**
  **filepath** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – The file path.
* **Returns:**
  The format of the file.
* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### Examples

```pycon
>>> resolve_format_from_filepath('output.mid')
'mid'
>>> resolve_format_from_filepath('output.wav')
'wav'
```

### tonal.util.string_to_note(note_or_notes=None, egress=<class 'list'>, \*\*note_kwargs)

Converts a string representation of a note to a music21 Note object.

* **Parameters:**
  **note_or_notes** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`Iterable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Iterable)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)] | [`None`](https://docs.python.org/3/builtins/constants.html#None)) – String representation of the note(s).
* **Returns:**
  The music21 Note object.
* **Return type:**
  `Note`

### Examples

```pycon
>>> string_to_note('C4')
<music21.note.Note C>
```

If you don’t specify a string (only keyword arguments), you get a partial
function. This is especially useful when you want to convert multiple strings.
Note also, in the example below, that the function is applied to a list of
strings.

```pycon
>>> my_str_to_note = string_to_note(quarterLength=2, microtone=50)
>>> notes = list(my_str_to_note(['C4', 'D4', 'E4']))
>>> note = notes[-1]
>>> print(f"{note.nameWithOctave=}, {note.duration.type=}, {note.pitch.microtone=}")
note.nameWithOctave='E4', note.duration.type='half', note.pitch.microtone=<music21.pitch.Microtone (+50c)>
```


# _autosummary/tonal.counterpoint.html.md

# tonal.counterpoint

Tools for counterpoint.

The `translate_in_scale` allows you to translate a sequence of notes, or multiple
tracks of notes by the given number of steps within the given scale.

```pycon
>>> stream = translate_in_scale(['C4', 'E4', 'B3', 'C4'], -2, 'C')
>>> stream
<music21.stream.Stream ...>
>>> note_names(stream)
['A3', 'C4', 'G3', 'A3']
```

For multiple tracks:

```pycon
>>> motif = [['C4', 'E4', 'G4'], ['A4', 'C5', 'E5']]
>>> translated_tracks = translate_in_scale(motif, -2, 'C')
>>> multi_note_names(translated_tracks)
[['A3', 'C4', 'E4'], ['F4', 'A4', 'C5']]
```

Using some other scales:

With a E major scale:

```pycon
>>> motif = [['E4', 'G#4', 'B4'], ['C#5', 'E5', 'G#5']]
>>> translated_tracks = translate_in_scale(motif, 1, 'E')
>>> multi_note_names(translated_tracks)
[['F#4', 'A4', 'C#5'], ['D#5', 'F#5', 'A5']]
```

With a D flat major scale:

```pycon
>>> motif = [['Db4', 'F4', 'Ab4'], ['Bb4', 'Db5', 'F5']]
>>> translated_tracks = translate_in_scale(motif, -3, 'Db')
>>> multi_note_names(translated_tracks)
[['A-3', 'C4', 'E-4'], ['F4', 'A-4', 'C5']]
```

Now let’s use a different, “custom” scale, as well as demonstrate the use
of a partial function to get a translator with a fixed input scale:

```pycon
>>> from functools import partial
>>> from music21.scale import HarmonicMinorScale
>>> translate = partial(
...     translate_in_scale, input_scale='A', scale_creator=HarmonicMinorScale
... )
>>> motif = [['A4', 'C5', 'E5'], ['G#5', 'A5', 'C6']]
>>> translated_tracks = translate(motif, 2)
>>> multi_note_names(translated_tracks)
[['C5', 'E5', 'G#5'], ['B5', 'C6', 'E6']]
```

### Functions

| [`translate_in_scale`](_autosummary/tonal.counterpoint.html.md#tonal.counterpoint.translate_in_scale)(motif, translation, ...)       | Translates the input notes or tracks by the given number of steps within the given scale.   |
|----------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------|
| [`translate_notes_in_scale`](_autosummary/tonal.counterpoint.html.md#tonal.counterpoint.translate_notes_in_scale)(input_notes, ...[, ...]) | Translates a sequence of notes by the given number of steps within the given scale.         |

### tonal.counterpoint.translate_in_scale(motif, translation, input_scale, \*, scale_creator=<class 'music21.scale.MajorScale'>)

Translates the input notes or tracks by the given number of steps within the given scale.

* **Parameters:**
  * **motif** ([`Union`](https://docs.python.org/3/library/typing.html#typing.Union)[`Stream`, [`Iterable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Iterable)[[`Union`](https://docs.python.org/3/library/typing.html#typing.Union)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `Note`]], [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`Union`](https://docs.python.org/3/library/typing.html#typing.Union)[`Stream`, [`Iterable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Iterable)[[`Union`](https://docs.python.org/3/library/typing.html#typing.Union)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `Note`]]]]]) – The motif; input notes or tracks.
  * **translation** ([`int`](https://docs.python.org/3/builtins/functions.html#int) | [`Iterable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Iterable)[[`int`](https://docs.python.org/3/builtins/functions.html#int)]) – The number of steps to translate the notes.
  * **input_scale** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | `Scale`) – The scale in which to perform the translation.
  * **scale_creator** ([`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)[[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)], `Scale`]) – A function to create a Scale from a string.
* **Returns:**
  A stream of translated notes or a list of streams of translated notes.
* **Return type:**
  `Stream` | [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[`Stream`]

### Examples

For a single track of notes:

```pycon
>>> stream = translate_in_scale(['C4', 'E4', 'B3', 'C4'], -2, 'C')
>>> stream
<music21.stream.Stream ...>
>>> note_names(stream)
['A3', 'C4', 'G3', 'A3']
```

For multiple tracks:

```pycon
>>> motif = [['C4', 'E4', 'G4'], ['A4', 'C5', 'E5']]
>>> translated_tracks = translate_in_scale(motif, -2, 'C')
>>> multi_note_names(translated_tracks)
[['A3', 'C4', 'E4'], ['F4', 'A4', 'C5']]
```

Using some other scales:

With a E major scale, and two translations:

```pycon
>>> motif = [['E4', 'G#4', 'B4'], ['C#5', 'E5', 'G#5']]
>>> translated_tracks = translate_in_scale(motif, [1, 2], 'E')
>>> multi_note_names(translated_tracks)
[['F#4', 'A4', 'C#5', 'G#4', 'B4', 'D#5'],
['D#5', 'F#5', 'A5', 'E5', 'G#5', 'B5']]
```

With a D flat major scale:

```pycon
>>> motif = [['Db4', 'F4', 'Ab4'], ['Bb4', 'Db5', 'F5']]
>>> translated_tracks = translate_in_scale(motif, -3, 'Db')
>>> multi_note_names(translated_tracks)
[['A-3', 'C4', 'E-4'], ['F4', 'A-4', 'C5']]
```

Now let’s use a different, “custom” scale, as well as demonstrate the use
of a partial function to get a translator with a fixed input scale:

```pycon
>>> from functools import partial
>>> from music21.scale import HarmonicMinorScale
>>> translate = partial(
...     translate_in_scale, input_scale='A', scale_creator=HarmonicMinorScale
... )
>>> motif = [['A4', 'C5', 'E5'], ['G#5', 'A5', 'C6']]
>>> translated_tracks = translate(motif, 2)
>>> multi_note_names(translated_tracks)
[['C5', 'E5', 'G#5'], ['B5', 'C6', 'E6']]
```

### tonal.counterpoint.translate_notes_in_scale(input_notes, translation, input_scale, \*, scale_creator=<class 'music21.scale.MajorScale'>)

Translates a sequence of notes by the given number of steps within the given scale.

* **Parameters:**
  * **input_notes** ([`Union`](https://docs.python.org/3/library/typing.html#typing.Union)[`Stream`, [`Iterable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Iterable)[[`Union`](https://docs.python.org/3/library/typing.html#typing.Union)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `Note`]]]) – The input notes.
  * **translation** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – The number of steps to translate the notes.
  * **input_scale** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | `Scale`) – The scale in which to perform the translation.
  * **scale_creator** ([`Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)[[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)], `Scale`]) – A function to create a Scale from a string.
* **Returns:**
  A stream of translated notes.
* **Return type:**
  `Stream`

### Examples

```pycon
>>> result_stream = translate_notes_in_scale(['C4', 'E4', 'B3', 'C4'], -2, 'C')
>>> note_names(result_stream)
['A3', 'C4', 'G3', 'A3']
```


# about-this-build.html.md

# About this build

This documentation was built on **2026-12-23 20:49 UTC** from commit c12eb3c on branch main, for **tonal 0.0.29** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | c12eb3cad37b5b73e3c4660a4e129c2a44050115 |
| Branch              | main                                     |
| Tags at this commit | 0.0.29                                   |
| Working tree        | clean                                    |
| Remote              | https://github.com/thorwhalen/tonal      |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | thorwhalen/tonal                                                              |
| Run          | 51434343356                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | 47f5e1141997d28f20b6dbba1c671c69daffdc8b (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.32  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                                         |
|---------------|-----------------------------------------|
| theme         | auto (Sphinx theme sphinxawesome_theme) |
| accent        | #8f3152                                 |
| api_generator | autosummary                             |
| ignore        | tests/, scrap/, examples/               |
| agent_outputs | true                                    |
| aggregates    | md                                      |
| ai_artifacts  | true                                    |

## Package on PyPI

Latest release: 0.0.29, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/thorwhalen/tonal && cd tonal
git checkout c12eb3cad37b5b73e3c4660a4e129c2a44050115
pip install "epythet==0.2.32"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).


