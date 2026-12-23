# tonal.chords

Tools for chords and chord progressions.

### Functions

| [`chord_to_notes`](#tonal.chords.chord_to_notes)(chord)                            | Parse a chord string and return the corresponding sequence of MIDI note numbers.          |
|---------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------|
| [`chords_to_midi`](#tonal.chords.chords_to_midi)([chord_sequence, ...])            | Generate a MIDI file from a chord sequence.                                               |
| [`chords_to_wav`](#tonal.chords.chords_to_wav)([chord_sequence, name, ...])       | Generate a WAV file directly from a chord sequence.                                       |
| [`play_arpeggio`](#tonal.chords.play_arpeggio)(notes, track, duration, \*[, ...]) | Play `notes` one after the other, sharing `duration` ticks equally.                       |
| [`play_simultaneously`](#tonal.chords.play_simultaneously)(notes, track, duration, \*)  | Play all `notes` at once, releasing them together after `duration` ticks.                 |
| [`process_chord_sequence`](#tonal.chords.process_chord_sequence)(chord_sequence[, ...])    | Preprocess a chord sequence, to make sure to add time, etc.                               |
| [`register_chord_render`](#tonal.chords.register_chord_render)(chord_renderer[, name])    | Register a chord renderer (usable as a decorator) so it can be named in `chords_to_midi`. |
| [`resolve_chord_render`](#tonal.chords.resolve_chord_render)(chord_renderer)             | Return a chord renderer given its registered name, or the callable itself.                |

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
