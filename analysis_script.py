import sys
import os
import random
import math
from typing import List, Dict, Tuple
from collections import Counter
from dataclasses import dataclass, field
from enum import Enum

# Import from chord_progression_generator.py
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from chord_progression_generator import (
    Key, Mode, GenerationConfig, ModeAwareHarmonicConstraintChecker, 
    ModeTransitionMatrixBuilder, ScaleDegreeChord, Chord,
    SAMPLE_CHORD_PROGRESSIONS, MODE_QUALITIES, QUALITY_INTERVALS,
    blend_with_randomness, midi_to_note, MODE_INTERVALS
)

@dataclass
class AnalysisResult:
    key: str
    mode: str
    length: int
    complexity: int
    randomness: float
    chords: List[Chord]
    chord_diversity: float
    transition_entropy: float
    harmonic_coherence: float
    adherence_to_rules: float
    constraint_activation_score: float
    structural_element_diversity: float

def generate_progression(config: GenerationConfig) -> List[Chord]:
    """Generate a chord progression without MIDI export."""
    key = config.key
    constraint_checker = ModeAwareHarmonicConstraintChecker(config.complexity, key.mode)

    # Sample database setup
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
    chord_sequences = []
    for progression in sample_db[key.mode.value]:
        try:
            absolute_progression = [chord.to_absolute_chord(key) for chord in progression]
            chord_sequences.append(absolute_progression)
        except ValueError:
            continue

    matrix_builder.build_from_data(chord_sequences)

    # Generation logic
    chords = []
    all_possible_degrees = [ScaleDegreeChord(d, MODE_QUALITIES[key.mode][d-1]) for d in range(1, 8)]
    all_possible_chords = [d.to_absolute_chord(key) for d in all_possible_degrees]

    current_state = []
    for i in range(config.length):
        if i == 0:
            next_degree = ScaleDegreeChord(1, MODE_QUALITIES[key.mode][0])
        else:
            current_abs = tuple(d.to_absolute_chord(key) for d in current_state)
            probs = matrix_builder.get_next_chord_probabilities(current_abs)
            blended_probs = blend_with_randomness(probs, config.randomness_factor, all_possible_chords)
            next_chord = random.choices(list(blended_probs.keys()), weights=list(blended_probs.values()))[0]
            next_degree = None
            for deg in all_possible_degrees:
                if deg.to_absolute_chord(key) == next_chord:
                    next_degree = deg
                    break
            if not next_degree:
                next_degree = ScaleDegreeChord(1, MODE_QUALITIES[key.mode][0])

        if current_state and not constraint_checker.is_valid_transition(current_state[-1], next_degree):
            valid_degrees = [d for d in all_possible_degrees if constraint_checker.is_valid_transition(current_state[-1], d)]
            if valid_degrees:
                next_degree = random.choice(valid_degrees)
            else:
                next_degree = ScaleDegreeChord(1, MODE_QUALITIES[key.mode][0])

        chords.append(next_degree.to_absolute_chord(key))
        current_state.append(next_degree)

    return chords

def compute_chord_diversity(chords: List[Chord]) -> float:
    """Ratio of unique chords to total chords."""
    if not chords:
        return 0.0
    unique_count = len(set(chords))
    return unique_count / len(chords)

def compute_transition_entropy(chords: List[Chord], matrix_builder: ModeTransitionMatrixBuilder) -> float:
    """Average entropy of transition probabilities used."""
    if len(chords) < 2:
        return 0.0
    
    entropies = []
    for i in range(1, len(chords)):
        current_state = tuple(chords[max(0, i-5):i])  # Use up to 5 previous chords
        probs = matrix_builder.get_next_chord_probabilities(current_state)
        if probs:
            entropy = -sum(p * math.log(p) for p in probs.values() if p > 0)
            entropies.append(entropy)
    
    return sum(entropies) / len(entropies) if entropies else 0.0

def compute_harmonic_coherence(chords: List[Chord], key: Key) -> float:
    """Percentage of chords that are diatonic (fit the scale)."""
    scale_notes = set(key.scale_notes)
    diatonic_count = 0
    for c in chords:
        root_midi = c.root_midi
        intervals = QUALITY_INTERVALS.get(c.quality, [0, 4, 7])
        chord_notes = [midi_to_note(root_midi + i) for i in intervals]
        if all(note in scale_notes for note in chord_notes):
            diatonic_count += 1
    return diatonic_count / len(chords) if chords else 0.0

def compute_adherence_to_rules(chords: List[Chord], constraint_checker: ModeAwareHarmonicConstraintChecker, key: Key) -> float:
    """Based on constraint violations during generation - for now, simplify to coherence."""
    # Since we don't track violations easily, use harmonic coherence as proxy
    return compute_harmonic_coherence(chords, key)

def compute_constraint_activation_score(complexity: int) -> float:
    """Score based on number of active constraints."""
    constraints = []
    if complexity >= 1:
        constraints.append('circle_of_fifths')
    if complexity >= 2:
        constraints.append('voice_leading')
    if complexity >= 3:
        constraints.append('cadence_enforcement')
    if complexity >= 4:
        constraints.append('secondary_dominants')
    if complexity >= 5:
        constraints.append('modulation')
    return len(constraints) / 5.0  # Normalize to 0-1

def compute_structural_element_diversity(chords: List[Chord]) -> float:
    """Diversity in chord qualities and extensions."""
    qualities = [c.quality for c in chords]
    extensions = [tuple(c.extensions) for c in chords]
    quality_diversity = len(set(qualities)) / len(qualities) if qualities else 0.0
    extension_diversity = len(set(extensions)) / len(extensions) if extensions else 0.0
    return (quality_diversity + extension_diversity) / 2.0

def analyze_progression(config: GenerationConfig) -> AnalysisResult:
    """Generate and analyze a single progression."""
    # Set seed for reproducibility
    if config.seed is not None:
        random.seed(config.seed)
    
    chords = generate_progression(config)
    
    constraint_checker = ModeAwareHarmonicConstraintChecker(config.complexity, config.key.mode)
    sample_db = {
        mode.value: SAMPLE_CHORD_PROGRESSIONS.get(mode, [])
        for mode in Mode
    }
    matrix_builder = ModeTransitionMatrixBuilder(sample_db)
    chord_sequences = []
    for progression in sample_db[config.key.mode.value]:
        try:
            absolute_progression = [chord.to_absolute_chord(config.key) for chord in progression]
            chord_sequences.append(absolute_progression)
        except ValueError:
            continue
    matrix_builder.build_from_data(chord_sequences)
    
    return AnalysisResult(
        key=config.key.root,
        mode=config.key.mode.value,
        length=config.length,
        complexity=config.complexity,
        randomness=config.randomness_factor,
        chords=chords,
        chord_diversity=compute_chord_diversity(chords),
        transition_entropy=compute_transition_entropy(chords, matrix_builder),
        harmonic_coherence=compute_harmonic_coherence(chords, config.key),
        adherence_to_rules=compute_adherence_to_rules(chords, constraint_checker, config.key),
        constraint_activation_score=compute_constraint_activation_score(config.complexity),
        structural_element_diversity=compute_structural_element_diversity(chords)
    )

def main():
    # Use first 30 combinations from batch_generator.py
    combinations = [
        ('C', 'major', 4, 1, 0.0),
        ('D', 'minor', 4, 1, 0.2),
        ('A', 'dorian', 4, 1, 0.5),
        ('G', 'phrygian', 4, 1, 0.8),
        ('Eb', 'lydian', 4, 1, 1.0),
        ('C', 'mixolydian', 4, 2, 0.0),
        ('D', 'locrian', 4, 2, 0.2),
        ('A', 'harmonic_minor', 4, 2, 0.5),
        ('G', 'major', 4, 2, 0.8),
        ('Eb', 'minor', 4, 2, 1.0),
        ('C', 'dorian', 8, 3, 0.0),
        ('D', 'phrygian', 8, 3, 0.2),
        ('A', 'lydian', 8, 3, 0.5),
        ('G', 'mixolydian', 8, 3, 0.8),
        ('Eb', 'locrian', 8, 3, 1.0),
        ('C', 'harmonic_minor', 8, 4, 0.0),
        ('D', 'major', 8, 4, 0.2),
        ('A', 'minor', 8, 4, 0.5),
        ('G', 'dorian', 8, 4, 0.8),
        ('Eb', 'phrygian', 8, 4, 1.0),
        ('C', 'lydian', 16, 5, 0.0),
        ('D', 'mixolydian', 16, 5, 0.2),
        ('A', 'locrian', 16, 5, 0.5),
        ('G', 'harmonic_minor', 16, 5, 0.8),
        ('Eb', 'major', 16, 5, 1.0),
        ('C', 'minor', 32, 1, 0.0),
        ('D', 'dorian', 32, 2, 0.2),
        ('A', 'phrygian', 32, 3, 0.5),
        ('G', 'lydian', 32, 4, 0.8),
        ('Eb', 'mixolydian', 32, 5, 1.0),
    ]
    
    results = []
    for key, mode, length, complexity, randomness in combinations:
        config = GenerationConfig(
            length=length,
            complexity=complexity,
            key=Key(key, Mode(mode)),
            randomness_factor=randomness,
            seed=42  # For reproducibility
        )
        result = analyze_progression(config)
        results.append(result)
    
    # Print tabular summary
    print("Chord Progression Analysis Results")
    print("=" * 120)
    print(f"{'Key':<3} {'Mode':<12} {'Len':<3} {'Comp':<4} {'Rand':<4} {'Div':<5} {'Ent':<5} {'Coh':<5} {'Adh':<5} {'CAS':<5} {'SED':<5} {'Chords'}")
    print("-" * 120)
    for r in results:
        chords_str = ' '.join([str(c) for c in r.chords[:5]]) + ('...' if len(r.chords) > 5 else '')
        print(f"{r.key:<3} {r.mode:<12} {r.length:<3} {r.complexity:<4} {r.randomness:<4.1f} {r.chord_diversity:<5.2f} {r.transition_entropy:<5.2f} {r.harmonic_coherence:<5.2f} {r.adherence_to_rules:<5.2f} {r.constraint_activation_score:<5.2f} {r.structural_element_diversity:<5.2f} {chords_str}")
    
    # Aggregate averages by parameter groups
    print("\nAggregate Averages by Parameter Groups")
    print("=" * 60)
    
    # By complexity
    complexity_groups = {}
    for r in results:
        if r.complexity not in complexity_groups:
            complexity_groups[r.complexity] = []
        complexity_groups[r.complexity].append(r)
    
    print("\nBy Complexity Level:")
    for comp, group in sorted(complexity_groups.items()):
        avg_div = sum(r.chord_diversity for r in group) / len(group)
        avg_ent = sum(r.transition_entropy for r in group) / len(group)
        avg_coh = sum(r.harmonic_coherence for r in group) / len(group)
        avg_adh = sum(r.adherence_to_rules for r in group) / len(group)
        avg_cas = sum(r.constraint_activation_score for r in group) / len(group)
        avg_sed = sum(r.structural_element_diversity for r in group) / len(group)
        print(f"Complexity {comp}: Div={avg_div:.2f}, Ent={avg_ent:.2f}, Coh={avg_coh:.2f}, Adh={avg_adh:.2f}, CAS={avg_cas:.2f}, SED={avg_sed:.2f}")
    
    # By length
    length_groups = {}
    for r in results:
        if r.length not in length_groups:
            length_groups[r.length] = []
        length_groups[r.length].append(r)
    
    print("\nBy Length:")
    for length, group in sorted(length_groups.items()):
        avg_div = sum(r.chord_diversity for r in group) / len(group)
        avg_ent = sum(r.transition_entropy for r in group) / len(group)
        avg_coh = sum(r.harmonic_coherence for r in group) / len(group)
        avg_adh = sum(r.adherence_to_rules for r in group) / len(group)
        avg_cas = sum(r.constraint_activation_score for r in group) / len(group)
        avg_sed = sum(r.structural_element_diversity for r in group) / len(group)
        print(f"Length {length}: Div={avg_div:.2f}, Ent={avg_ent:.2f}, Coh={avg_coh:.2f}, Adh={avg_adh:.2f}, CAS={avg_cas:.2f}, SED={avg_sed:.2f}")

if __name__ == "__main__":
    main()