import argparse
import datetime
import random
from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional
from enum import Enum

# Assuming music21 is installed
# pip install music21
try:
    from music21 import chord, stream, midi, tempo
except ImportError:
    print("music21 library is required. Install with: pip install music21")
    exit(1)


def midi_to_note(midi: int) -> str:
    notes = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    return notes[midi % 12]


class Mode(Enum):
    MAJOR = "major"
    DORIAN = "dorian"
    PHRYGIAN = "phrygian"
    LYDIAN = "lydian"
    MIXOLYDIAN = "mixolydian"
    LOCRIAN = "locrian"
    HARMONIC_MINOR = "harmonic_minor"
    MINOR = "minor"


MODE_INTERVALS = {
    Mode.MAJOR: [0, 2, 4, 5, 7, 9, 11],
    Mode.DORIAN: [0, 2, 3, 5, 7, 9, 10],
    Mode.PHRYGIAN: [0, 1, 3, 5, 7, 8, 10],
    Mode.LYDIAN: [0, 2, 4, 6, 7, 9, 11],
    Mode.MIXOLYDIAN: [0, 2, 4, 5, 7, 9, 10],
    Mode.MINOR: [0, 2, 3, 5, 7, 8, 10],
    Mode.LOCRIAN: [0, 1, 3, 5, 6, 8, 10],
    Mode.HARMONIC_MINOR: [0, 2, 3, 5, 7, 8, 11],
}


MODE_QUALITIES = {
    Mode.MAJOR: ['maj', 'min', 'min', 'maj', 'maj', 'min', 'dim'],
    Mode.MINOR: ['min', 'dim', 'maj', 'min', 'min', 'maj', 'maj'],
    Mode.DORIAN: ['min', 'min', 'maj', 'maj', 'maj', 'dim', 'dim'],
    Mode.PHRYGIAN: ['min', 'maj', 'maj', 'min', 'dim', 'maj', 'min'],
    Mode.LYDIAN: ['maj', 'maj', 'min', 'dim', 'maj', 'min', 'min'],
    Mode.MIXOLYDIAN: ['maj', 'min', 'dim', 'maj', 'maj', 'min', 'maj'],
    Mode.LOCRIAN: ['dim', 'maj', 'min', 'min', 'maj', 'maj', 'min'],
    Mode.HARMONIC_MINOR: ['min', 'dim', 'aug', 'min', 'maj', 'maj', 'dim'],
}


QUALITY_INTERVALS = {
    'maj': [0, 4, 7],
    'min': [0, 3, 7],
    'dim': [0, 3, 6],
    'aug': [0, 4, 8],
    'sus4': [0, 5, 7],
    'sus2': [0, 2, 7],
    '7': [0, 4, 7, 10],
    'maj7': [0, 4, 7, 11],
    'min7': [0, 3, 7, 10],
    'dim7': [0, 3, 6, 9],
    'aug7': [0, 4, 8, 10],
    '9': [0, 4, 7, 10, 14],
    '11': [0, 4, 7, 10, 14, 17],
    '13': [0, 4, 7, 10, 14, 17, 21],
}


@dataclass
class Key:
    root: str = 'C'
    mode: Mode = Mode.MAJOR

    @property
    def root_midi(self) -> int:
        root_notes = {'C': 60, 'C#': 61, 'D': 62, 'D#': 63, 'E': 64, 'F': 65, 'F#': 66, 'G': 67, 'G#': 68, 'A': 69, 'A#': 70, 'B': 71}
        return root_notes.get(self.root, 60)

    @property
    def scale_notes(self) -> List[str]:
        intervals = MODE_INTERVALS[self.mode]
        return [midi_to_note(self.root_midi + i) for i in intervals]


@dataclass
class Chord:
    root: str  # 'C', 'D', etc.
    quality: str  # 'maj', 'min', 'dim', 'aug', 'sus4', 'sus2', etc.
    extensions: List[str] = field(default_factory=list)  # Optional: '7', '9', '11', '13', etc.
    inversion: int = 0  # 0: root position, 1: first inversion, 2: second inversion, 3: third inversion
    @property
    def root_midi(self) -> int:
        root_notes = {'C': 60, 'C#': 61, 'D': 62, 'D#': 63, 'E': 64, 'F': 65, 'F#': 66, 'G': 67, 'G#': 68, 'A': 69, 'A#': 70, 'B': 71}
        return root_notes.get(self.root, 60)

    def __str__(self):
        ext = ''.join(self.extensions) if self.extensions else ''
        inv = f"/{self.inversion}" if self.inversion > 0 else ''
        return f"{self.root}{self.quality}{ext}{inv}"

    def __hash__(self):
        return hash((self.root, self.quality, tuple(self.extensions), self.inversion))

    def __eq__(self, other):
        return isinstance(other, Chord) and (self.root, self.quality, tuple(self.extensions), self.inversion) == (other.root, other.quality, tuple(self.extensions), other.inversion)


@dataclass
class ScaleDegreeChord:
    degree: int  # 1-7
    quality: str = 'maj'
    extensions: List[str] = field(default_factory=list)
    inversion: int = 0

    def to_absolute_chord(self, key: Key) -> Chord:
        if not (1 <= self.degree <= 7):
            raise ValueError("Degree must be between 1 and 7")
        root = key.scale_notes[self.degree - 1]
        return Chord(root, self.quality, self.extensions, self.inversion)


SAMPLE_CHORD_PROGRESSIONS = {
    Mode.MAJOR: [
        [ScaleDegreeChord(1, 'maj'), ScaleDegreeChord(4, 'maj'), ScaleDegreeChord(5, 'maj'), ScaleDegreeChord(1, 'maj')],
        [ScaleDegreeChord(1, 'maj'), ScaleDegreeChord(5, 'maj'), ScaleDegreeChord(6, 'min'), ScaleDegreeChord(4, 'maj'), ScaleDegreeChord(5, 'maj'), ScaleDegreeChord(1, 'maj')],
        [ScaleDegreeChord(1, 'maj'), ScaleDegreeChord(6, 'min'), ScaleDegreeChord(4, 'maj'), ScaleDegreeChord(5, 'maj')],
    ],
    Mode.MINOR: [
        [ScaleDegreeChord(1, 'min'), ScaleDegreeChord(4, 'min'), ScaleDegreeChord(5, 'min'), ScaleDegreeChord(1, 'min')],
        [ScaleDegreeChord(1, 'min'), ScaleDegreeChord(6, 'maj'), ScaleDegreeChord(3, 'maj'), ScaleDegreeChord(7, 'maj'), ScaleDegreeChord(1, 'min')],
        [ScaleDegreeChord(1, 'min'), ScaleDegreeChord(4, 'min'), ScaleDegreeChord(5, 'min'), ScaleDegreeChord(6, 'maj'), ScaleDegreeChord(7, 'maj'), ScaleDegreeChord(1, 'min')],
    ],
    Mode.DORIAN: [
        [ScaleDegreeChord(1, 'min'), ScaleDegreeChord(5, 'maj'), ScaleDegreeChord(6, 'dim'), ScaleDegreeChord(1, 'min')],
        [ScaleDegreeChord(1, 'min'), ScaleDegreeChord(4, 'maj'), ScaleDegreeChord(5, 'maj'), ScaleDegreeChord(1, 'min')],
    ],
    Mode.PHRYGIAN: [
        [ScaleDegreeChord(1, 'min'), ScaleDegreeChord(3, 'maj'), ScaleDegreeChord(7, 'min'), ScaleDegreeChord(1, 'min')],
        [ScaleDegreeChord(1, 'min'), ScaleDegreeChord(4, 'min'), ScaleDegreeChord(5, 'dim'), ScaleDegreeChord(1, 'min')],
    ],
    Mode.LYDIAN: [
        [ScaleDegreeChord(1, 'maj'), ScaleDegreeChord(4, 'maj'), ScaleDegreeChord(5, 'maj'), ScaleDegreeChord(1, 'maj')],
        [ScaleDegreeChord(1, 'maj'), ScaleDegreeChord(2, 'min'), ScaleDegreeChord(5, 'maj'), ScaleDegreeChord(1, 'maj')],
    ],
    Mode.MIXOLYDIAN: [
        [ScaleDegreeChord(1, 'maj'), ScaleDegreeChord(5, 'maj'), ScaleDegreeChord(6, 'min'), ScaleDegreeChord(1, 'maj')],
        [ScaleDegreeChord(1, 'maj'), ScaleDegreeChord(7, 'maj'), ScaleDegreeChord(5, 'maj'), ScaleDegreeChord(1, 'maj')],
    ],
    Mode.LOCRIAN: [
        [ScaleDegreeChord(1, 'dim'), ScaleDegreeChord(5, 'dim'), ScaleDegreeChord(4, 'min'), ScaleDegreeChord(1, 'dim')],
        [ScaleDegreeChord(1, 'dim'), ScaleDegreeChord(2, 'maj'), ScaleDegreeChord(5, 'dim'), ScaleDegreeChord(1, 'dim')],
    ],
    Mode.HARMONIC_MINOR: [
        [ScaleDegreeChord(1, 'min'), ScaleDegreeChord(4, 'min'), ScaleDegreeChord(5, 'maj'), ScaleDegreeChord(1, 'min')],
        [ScaleDegreeChord(1, 'min'), ScaleDegreeChord(6, 'maj'), ScaleDegreeChord(7, 'maj'), ScaleDegreeChord(1, 'min')],
    ],
}


ModeTransitionMatrices = Dict[int, Dict[Tuple[Chord, ...], Dict[Chord, float]]]


@dataclass
class GenerationConfig:
    length: int
    complexity: int
    key: Key = field(default_factory=lambda: Key())
    tempo: int = 120
    allow_modulation: bool = False
    randomness_factor: float = 0.5
    use_extensions: bool = False
    start_degree: int = 1
    transition_order: int = 5
    seed: Optional[int] = None


@dataclass
class ExportConfig:
    tempo: int = 120
    instrument: int = 0  # Piano


class ModeTransitionMatrixBuilder:
    def __init__(self, sample_database: Dict[str, List[List[ScaleDegreeChord]]]):
        self.sample_database = sample_database
        self.matrices: ModeTransitionMatrices = {}

    def build_from_data(self, chord_sequences: List[List[Chord]], max_order: int = 5):
        """Build transition matrices from chord sequences."""
        for order in range(1, max_order + 1):
            matrix = {}
            for sequence in chord_sequences:
                for i in range(len(sequence) - order):
                    state = tuple(sequence[i:i+order])
                    next_chord = sequence[i+order]
                    if state not in matrix:
                        matrix[state] = {}
                    if next_chord not in matrix[state]:
                        matrix[state][next_chord] = 0
                    matrix[state][next_chord] += 1
            # Normalize to probabilities
            for state, next_dict in matrix.items():
                total = sum(next_dict.values())
                if total == 0:
                    continue
                for ch, count in next_dict.items():
                    next_dict[ch] = count / total
            self.matrices[order] = matrix

    def get_next_chord_probabilities(self, current_state: Tuple[Chord, ...]) -> Dict[Chord, float]:
        order = len(current_state)
        if order in self.matrices and current_state in self.matrices[order]:
            return self.matrices[order][current_state].copy()
        # Fallback to lower orders or random if no data
        for o in range(order - 1, 0, -1):
            state = current_state[-o:]
            if o in self.matrices and state in self.matrices[o]:
                return self.matrices[o][state].copy()
        # If no transitions found, return uniform probabilities for common chords
        common_chords = [
            Chord('C', 'maj'), Chord('D', 'min'), Chord('E', 'min'), Chord('F', 'maj'),
            Chord('G', 'maj'), Chord('A', 'min'), Chord('B', 'dim'),
            Chord('C', 'sus4'), Chord('D', 'sus2'), Chord('A', 'sus4'), Chord('E', 'maj'),
            Chord('G', '7'), Chord('A', 'min7'), Chord('B', 'dim7'),
            Chord('C', 'maj7'), Chord('D', 'min7'), Chord('E', '13'),
        ]
        return {ch: 1.0 / len(common_chords) for ch in common_chords}


class ModeAwareHarmonicConstraintChecker:
    def __init__(self, complexity: int, mode: Mode):
        self.mode = mode
        self.complexity = complexity
        self.constraints = self._load_mode_constraints()

    def _load_mode_constraints(self) -> List[str]:
        constraints = []
        if self.complexity >= 1:
            constraints.append('circle_of_fifths')
        if self.complexity >= 2:
            constraints.append('voice_leading')
        if self.complexity >= 3:
            constraints.append('cadence_enforcement')
        if self.complexity >= 4:
            constraints.append('secondary_dominants')
        if self.complexity >= 5:
            constraints.append('modulation')
        # Mode-specific constraints
        if self.mode == Mode.DORIAN:
            constraints.append('dorian_specific')
        # Add more if needed for other modes

        return constraints

    def is_valid_transition(self, from_degree: ScaleDegreeChord, to_degree: ScaleDegreeChord) -> bool:
        print(f"Checking transition from {from_degree} to {to_degree}")
        # Relative constraints based on scale degrees
        if 'circle_of_fifths' in self.constraints:
            print("circle_of_fifths constraint active")
            # Define relative fifths transitions for each mode
            fifths_transitions = {
                Mode.MAJOR: {1: 5, 5: 2, 2: 6, 6: 3, 3: 7, 7: 4, 4: 1},  # I->V, V->ii, etc.
                Mode.MINOR: {1: 5, 5: 2, 2: 6, 6: 3, 3: 7, 7: 4, 4: 1},  # Similar
                Mode.DORIAN: {1: 5, 5: 2, 2: 6, 6: 3, 3: 7, 7: 4, 4: 1},   # Similar
                Mode.PHRYGIAN: {1: 5, 5: 2, 2: 6, 6: 3, 3: 7, 7: 4, 4: 1},
                Mode.LYDIAN: {1: 5, 5: 2, 2: 6, 6: 3, 3: 7, 7: 4, 4: 1},
                Mode.MIXOLYDIAN: {1: 5, 5: 2, 2: 6, 6: 3, 3: 7, 7: 4, 4: 1},
                Mode.LOCRIAN: {1: 5, 5: 2, 2: 6, 6: 3, 3: 7, 7: 4, 4: 1},
                Mode.HARMONIC_MINOR: {1: 5, 5: 2, 2: 6, 6: 3, 3: 7, 7: 4, 4: 1},
            }
            if to_degree.degree != fifths_transitions.get(self.mode, {}).get(from_degree.degree, from_degree.degree):
                if self.complexity < 3:
                    if random.random() < 0.3:  # 30% chance to allow violation
                        pass
                    else:
                        print("Returning False due to fifths violation (complexity <3 and random >=0.3)")
                        return False
                else:
                    print("Returning False due to fifths violation (complexity >=3)")
                    return False
        if 'voice_leading' in self.constraints:
            print("voice_leading constraint active")
            # Simple voice leading: prefer small interval movements
            interval = abs(to_degree.degree - from_degree.degree)
            if interval > 2 and random.random() < 0.7:  # 70% chance to reject large leaps
                print("Returning False due to voice leading violation")
                return False
        # Add more constraint checks as needed
        print("Returning True - transition is valid")
        return True


def blend_with_randomness(probabilities: Dict[Chord, float], randomness_factor: float, all_possible_chords: List[Chord]) -> Dict[Chord, float]:
    """Blend transition probabilities with uniform randomness based on randomness_factor."""
    if randomness_factor == 0.0:
        return probabilities

    uniform_prob = 1.0 / len(all_possible_chords)
    uniform_probs = {chord: uniform_prob for chord in all_possible_chords}

    blended = {}
    for chord in all_possible_chords:
        prob_from_matrix = probabilities.get(chord, 0.0)
        prob_from_uniform = uniform_probs.get(chord, 0.0)
        blended[chord] = (prob_from_matrix * (1 - randomness_factor)) + (prob_from_uniform * randomness_factor)

    # Normalize to ensure sum = 1
    total = sum(blended.values())
    if total > 0:
        blended = {chord: prob / total for chord, prob in blended.items()}

    return blended


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Generate chord progressions')
    parser.add_argument('--key', type=str, default='C', help='Key root note')
    parser.add_argument('--mode', type=str, default='major', help='Mode (major, minor, dorian, phrygian, lydian, mixolydian, locrian, harmonic_minor)')
    parser.add_argument('--length', type=int, default=4, help='Length of progression')
    parser.add_argument('--complexity', type=int, default=1, help='Complexity level')
    parser.add_argument('--seed', type=int, default=None, help='Random seed for reproducible results')
    parser.add_argument('--tempo', type=int, default=120, help='Tempo in BPM')
    parser.add_argument('--instrument', type=int, default=0, help='MIDI instrument number (0-127)')
    parser.add_argument('--allow-modulation', action='store_true', help='Allow key modulation during generation')
    parser.add_argument('--use-extensions', action='store_true', help='Use chord extensions (7ths, 9ths, etc.)')
    parser.add_argument('--start-degree', type=int, default=1, choices=range(1, 8), help='Starting chord degree (1-7)')
    parser.add_argument('--transition-order', type=int, default=5, help='Maximum order for transition matrix')
    parser.add_argument('--randomness', type=float, default=0.5, help='Randomness factor (0.0 to 1.0)')
    args = parser.parse_args()

    key = Key(args.key, Mode(args.mode.lower()))
    config = GenerationConfig(length=args.length, complexity=args.complexity, key=key, tempo=args.tempo, allow_modulation=args.allow_modulation, randomness_factor=args.randomness, seed=args.seed, use_extensions=args.use_extensions, start_degree=args.start_degree, transition_order=args.transition_order)

    # Set random seed if provided
    if config.seed is not None:
        random.seed(config.seed)

    constraint_checker = ModeAwareHarmonicConstraintChecker(config.complexity, key.mode)

    # For now, use hardcoded sample database
    sample_db = {
        'major': SAMPLE_CHORD_PROGRESSIONS.get(Mode.MAJOR, []),
        'minor': SAMPLE_CHORD_PROGRESSIONS.get(Mode.MINOR, []),
        'dorian': SAMPLE_CHORD_PROGRESSIONS.get(Mode.DORIAN, []),
        'phrygian': SAMPLE_CHORD_PROGRESSIONS.get(Mode.PHRYGIAN, []),
        'lydian': SAMPLE_CHORD_PROGRESSIONS.get(Mode.LYDIAN, []),
        'mixolydian': SAMPLE_CHORD_PROGRESSIONS.get(Mode.MIXOLYDIAN, []),
        'locrian': SAMPLE_CHORD_PROGRESSIONS.get(Mode.LOCRIAN, []),
        'harmonic_minor': SAMPLE_CHORD_PROGRESSIONS.get(Mode.HARMONIC_MINOR, []),
    }

    matrix_builder = ModeTransitionMatrixBuilder(sample_db)
    # Build transition matrix from samples
    chord_sequences = []
    for progression in sample_db[key.mode.value]:
        try:
            absolute_progression = [chord.to_absolute_chord(key) for chord in progression]
            chord_sequences.append(absolute_progression)
        except ValueError as e:
            print(f"Error in progression: {e}")
            continue

    matrix_builder.build_from_data(chord_sequences, max_order=config.transition_order)

    print(f"Scale notes: {key.scale_notes}")
    print(f"Generating progression in {key.root} {key.mode.value} with length {config.length}, complexity {config.complexity}")

    # Enhanced generation: use transition matrix and constraints
    chords = []
    all_possible_degrees = [ScaleDegreeChord(d, MODE_QUALITIES[key.mode][d-1]) for d in range(1, 8)]
    all_possible_chords = [d.to_absolute_chord(key) for d in all_possible_degrees]

    current_state = []
    for i in range(config.length):
        if i == 0:
            # Start with specified degree
            start_quality = MODE_QUALITIES[key.mode][config.start_degree - 1]
            next_degree = ScaleDegreeChord(config.start_degree, start_quality)
            # Add extensions if enabled
            if config.use_extensions:
                possible_extensions = ['7', '9', '11', '13']
                if random.random() < 0.3:  # 30% chance to add an extension
                    next_degree.extensions.append(random.choice(possible_extensions))
            # Start with tonic
            next_degree = ScaleDegreeChord(1, MODE_QUALITIES[key.mode][0])
        else:
            # Use transition matrix
            current_abs = tuple(d.to_absolute_chord(key) for d in current_state)
            probs = matrix_builder.get_next_chord_probabilities(current_abs)
            blended_probs = blend_with_randomness(probs, config.randomness_factor, all_possible_chords)
            next_chord = random.choices(list(blended_probs.keys()), weights=list(blended_probs.values()))[0]
            # Find corresponding degree
            next_degree = None
            for deg in all_possible_degrees:
                if deg.to_absolute_chord(key) == next_chord:
                    next_degree = deg
                    break
            if not next_degree:
                next_degree = ScaleDegreeChord(1, MODE_QUALITIES[key.mode][0])  # Fallback
            # Add extensions if enabled
            if config.use_extensions and not next_degree.extensions:
                possible_extensions = ['7', '9', '11', '13']
                if random.random() < 0.3:  # 30% chance to add an extension
                    next_degree.extensions.append(random.choice(possible_extensions))
            # Add extensions if enabled
            if next_degree and config.use_extensions and not next_degree.extensions:
                possible_extensions = ['7', '9', '11', '13']
                if random.random() < 0.3:  # 30% chance to add an extension
                    next_degree.extensions.append(random.choice(possible_extensions))
                next_degree = ScaleDegreeChord(1, MODE_QUALITIES[key.mode][0])  # Fallback

        # Check constraints
        if current_state and not constraint_checker.is_valid_transition(current_state[-1], next_degree):
            # Fallback to random valid
            valid_degrees = [d for d in all_possible_degrees if constraint_checker.is_valid_transition(current_state[-1], d)]
            if valid_degrees:
                next_degree = random.choice(valid_degrees)
            else:
                next_degree = ScaleDegreeChord(1, MODE_QUALITIES[key.mode][0])

        chords.append(next_degree.to_absolute_chord(key))
        current_state.append(next_degree)

    print("Generated chords:", [str(c) for c in chords])

    # Create MIDI with extensions and inversions
    s = stream.Stream()
    root_notes = {'C': 60, 'C#': 61, 'D': 62, 'D#': 63, 'E': 64, 'F': 65, 'F#': 66, 'G': 67, 'G#': 68, 'A': 69, 'A#': 70, 'B': 71}
    for c in chords:
        root_midi = root_notes.get(c.root, 60)
        intervals = QUALITY_INTERVALS.get(c.quality, [0, 4, 7])
        # Add extensions
        for ext in c.extensions:
            if ext in QUALITY_INTERVALS:
                intervals.extend(QUALITY_INTERVALS[ext][3:])  # Add additional intervals
        intervals = list(set(intervals))  # Remove duplicates
        notes = [root_midi + i for i in intervals]
        # Apply inversion
        if c.inversion > 0:
            notes = notes[c.inversion:] + [n + 12 for n in notes[:c.inversion]]
        m21_chord = chord.Chord(notes)
        s.append(m21_chord)

    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    hash_suffix = hex(random.randint(0, 0xFFFFFF))[2:].zfill(6)
    filename = f"chord_prog_{timestamp}_L{config.length}_C{config.complexity}_K{key.root}_M{args.mode[:4]}_R{config.randomness_factor}_{hash_suffix}.mid"
    s.write('midi', fp=filename)

    print(f"MIDI file created: {filename}")