"""Tools for chords and chord progressions."""

from mido import MidiFile, MidiTrack, Message
import subprocess
from typing import Tuple, Dict
from collections.abc import Sequence, Callable, Mapping
import os
import re
from config2py import process_path
from tonal.util import (
    DFLT_OUTPUT_NAME,
    DFLT_MIDI_OUTPUT,
    DFLT_SOUNDFONT,
    note_name_pattern,
    parse_note_name,
    add_pattern_aliases,
)
from tonal.notes import root_notes, chord_quality
from music21.note import Note

DFLT_CHORD_SEQUENCE = [
    ("Bdim", 120),
    ("Em11", 120),
    ("Amin9", 120),
    ("Dm7", 120),
    "G7",
    "Cmaj7",
]

# Type aliases for this module
Chord = str
Notes = Sequence[int]
ChordTimed = tuple[Chord, Notes]
ChordSequence = Sequence[ChordTimed]
ChordDefinitions = Callable[[Chord], Notes]
ChordRenderer = Callable[[Notes, any, int], None]


_letter_root_re = re.compile(r"[A-Ga-g][#b]?")


def _candidate_roots(chord: str) -> list[tuple[str, int]]:
    """The one or two ``(root_key, root_len)`` readings of the start of ``chord``.

    One is the longest registered root (Anglo and Latin, see `tonal.notes`) that starts
    it, ignoring case. The other is a letter name, for the chords where the solfege name
    takes a letter of the quality: ``Fadd9`` is F + add9, not fa + dd9. It comes first if
    it is upper-case. A sharp or flat always belongs to the root, never to the quality.

    >>> _candidate_roots("Fadd9"), _candidate_roots("fa7")
    ([('F', 1), ('fa', 2)], [('fa', 2), ('F', 1)])
    >>> _candidate_roots("solb7"), _candidate_roots("Bb7")
    ([('solb', 4)], [('Bb', 2)])
    """
    registered = [k for k in root_notes if chord.lower().startswith(k.lower())]
    if not registered:
        return []
    # Of two that differ by case only, the one that is spelled like the chord
    longest = max(registered, key=lambda k: (len(k), chord.startswith(k)))
    candidates = [longest]
    letter = _letter_root_re.match(chord)
    if letter and longest[-1] not in "#b":
        name = letter.group()[0].upper() + letter.group()[1:]
        if name in root_notes:
            candidates.insert(0 if chord[0].isupper() else 1, name)
    return [(root, len(root)) for root in dict.fromkeys(candidates)]


_alteration_re = re.compile(r"[#b]\d+")
_add_re = re.compile(r"add\d+")


def _strip_bass(quality_extension: str) -> str:
    """Drop a slash bass note: ``^7/G`` -> ``^7``."""
    return quality_extension.strip().split("/", 1)[0]


def _simplify_quality_extension(quality_extension: str) -> str:
    """Simplify a chord quality string to something in `chord_quality`.

    This is intentionally conservative: it will ignore common alterations
    (e.g. '7b9', '^7#11') by stripping the alteration suffix and keeping the
    base quality.
    """
    qe = _strip_bass(quality_extension or "")
    if qe in chord_quality:
        return qe

    # Normalize some common spellings
    qe = qe.replace("sus4", "sus")

    # Strip alterations like b9, #11, b13, etc.
    qe2 = _alteration_re.sub("", qe)
    qe2 = _add_re.sub("", qe2)
    qe2 = qe2.strip()
    if qe2 in chord_quality:
        return qe2

    return qe


def chord_to_notes(chord: Chord) -> list[int]:
    """
    Parse a chord string and return the corresponding sequence of MIDI note numbers.

    :param chord: The chord string (e.g., 'Cmaj7').
    :return: A sequence of MIDI note numbers representing the chord.

    A root can be a letter or a solfege name. An upper-case letter followed by a known
    quality is read as that letter, so ``Do7`` is D diminished 7 (iReal's ``o7``); write
    ``do7`` or ``C7`` for the dominant seventh on C. With an alteration it is C again
    (``Do7b9``, ``Do7#11``), as no diminished chord is spelled like that.

    >>> chord_to_notes("Fadd9"), chord_to_notes("fa7")
    ([65, 69, 72, 79], [65, 69, 72, 75])
    >>> chord_to_notes("Do7") == chord_to_notes("Ddim7"), chord_to_notes("do7") == chord_to_notes("C7")
    (True, True)
    """
    chord = chord.strip()
    candidates = _candidate_roots(chord)
    if not candidates:
        raise ValueError(f"Unknown root note in chord: {chord!r}")

    # A quality that is spelled out wins over one found by dropping alterations; for
    # those the longest root comes first, so that ``Do7#11`` is do + 7#11, not D + o7#11.
    longest_first = sorted(candidates, key=lambda c: -c[1])
    for quality_of, roots in (
        (_strip_bass, candidates),
        (_simplify_quality_extension, longest_first),
    ):
        for root, root_len in roots:
            intervals = chord_quality.get(quality_of(chord[root_len:]))
            if intervals is not None:
                return [root_notes[root] + int(interval) for interval in intervals]

    _, root_len = candidates[0]
    raise ValueError(
        f"Unknown quality/extension: {_simplify_quality_extension(chord[root_len:])}"
    )


if not os.path.exists(DFLT_SOUNDFONT):
    from warnings import warn

    warn(f"Soundfont not found at {DFLT_SOUNDFONT}")


chord_renders = {}


def register_chord_render(chord_renderer: ChordRenderer, name=None):
    """Register a chord renderer (usable as a decorator) so it can be named in ``chords_to_midi``."""
    if name is None:
        name = chord_renderer.__name__
    chord_renders[name] = chord_renderer
    return chord_renderer


@register_chord_render
def play_simultaneously(
    notes: Sequence[int], track: MidiTrack, duration: int, *, velocity=64
):
    """Play all ``notes`` at once, releasing them together after ``duration`` ticks."""
    v = velocity
    for note in notes:
        track.append(Message("note_on", note=note, velocity=v, time=0))
    _notes = iter(notes)
    track.append(Message("note_off", note=next(_notes), velocity=v, time=duration))
    for note in _notes:
        track.append(Message("note_off", note=note, velocity=v, time=0))


# TODO: Need a better implementation for arpeggios.
@register_chord_render
def play_arpeggio(
    notes: Sequence[int], track: MidiTrack, duration: int, *, velocity=64
):
    """Play ``notes`` one after the other, sharing ``duration`` ticks equally."""
    v = velocity
    note_duration = duration // len(notes)
    current_time = 0
    for note in notes:
        track.append(Message("note_on", note=note, velocity=v, time=current_time))
        current_time += note_duration
        track.append(Message("note_off", note=note, velocity=v, time=current_time))


def resolve_chord_render(chord_renderer: ChordRenderer) -> ChordRenderer:
    """Return a chord renderer given its registered name, or the callable itself."""
    if isinstance(chord_renderer, str):
        name = chord_renderer
        chord_renderer = chord_renders.get(name)
        if chord_renderer is None:
            raise ValueError(
                f"Unknown chord renderer: {name}. "
                f"(Available: {', '.join(chord_renders)}). "
                "You can register a new chord renderer with `register_chord_render`."
            )
        return chord_renderer
    return chord_renderer


DFLT_DURATION = 240 * 4


def process_chord_sequence(
    chord_sequence: ChordSequence, default_duration=DFLT_DURATION
):
    """Preprocess a chord sequence, to make sure to add time, etc."""
    for chord in chord_sequence:
        if isinstance(chord, str):
            yield chord, default_duration
        elif isinstance(chord, tuple):
            yield chord
        else:
            raise ValueError(f"Invalid chord: {chord}")


def chords_to_midi(
    chord_sequence: ChordSequence = DFLT_CHORD_SEQUENCE,
    *,
    output_file: str = None,  # DFLT_MIDI_OUTPUT,
    render_chord: ChordRenderer = play_simultaneously,
    chord_definitions: ChordDefinitions = chord_to_notes,
):
    """
    Generate a MIDI file from a chord sequence.

    :param chord_sequence: List of tuples containing chords and their duration.
    :param chord_definitions: Dictionary mapping chords to MIDI note patterns.
    :param output_file: Name of the output MIDI file.
    :param render_chord: Function defining how the chords should be played.
    """
    midi = MidiFile()
    track = MidiTrack()
    midi.tracks.append(track)

    render_chord = resolve_chord_render(render_chord)
    chord_sequence = process_chord_sequence(chord_sequence)

    track.append(Message("program_change", program=0, time=0))  # Acoustic Grand Piano

    for chord, duration in chord_sequence:
        pattern = chord_definitions(chord)
        if pattern:
            render_chord(pattern, track, duration)

    if output_file:
        midi.save(output_file)
        return output_file
    else:
        return midi


def chords_to_wav(
    chord_sequence: ChordSequence = DFLT_CHORD_SEQUENCE,
    name: str = DFLT_OUTPUT_NAME,
    *,
    chord_definitions: ChordDefinitions = chord_to_notes,
    soundfont: str = DFLT_SOUNDFONT,
    render_chord: ChordRenderer = play_simultaneously,
):
    """
    Generate a WAV file directly from a chord sequence.

    :param chord_sequence: List of tuples containing chords and their duration.
    :param name: Base name for the output MIDI and WAV files.
    :param chord_definitions: Dictionary mapping chords to MIDI note patterns.
    :param soundfont: Path to the SoundFont file.
    :param render_chord: Function defining how the chords should be played.
    """
    from tonal.converters import midi_to_wav

    midi_file = f"{name}.mid"
    wav_file = f"{name}.wav"

    chords_to_midi(
        chord_sequence,
        chord_definitions=chord_definitions,
        output_file=midi_file,
        render_chord=render_chord,
    )
    midi_to_wav(midi_file=midi_file, output_wav=wav_file, soundfont=soundfont)
    return wav_file
