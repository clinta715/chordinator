# Chord Progression Generator Architecture Design

## System Architecture Diagram

```mermaid
graph TD
    A[Data Collector] --> B[Transition Matrix Builder]
    B --> C[Chord Progression Generator]
    C --> D[Harmonic Constraint Engine]
    D --> C
    C --> E[MIDI Exporter]
    E --> F[MIDI File with Unique Name]

    G[User Configuration] --> C
    H[Training Data] --> B
```

This diagram shows the flow from data collection through matrix building, generation with constraints, and final MIDI export.
# Chord Progression Generator Architecture Design

## Overview
This architecture designs a modular program to generate variable-length chord progressions of varying complexity using Markov chain algorithms with harmonic constraints. Progressions are output to MIDI files with unique names. The design adapts concepts from Markov chain music composition research, extending note-based transitions to chord-based sequences while incorporating randomization with constraints.

## Main Components

### 1. Data Collector
- **Purpose**: Extracts chord data from input sources (MIDI files, chord databases, or manual input).
- **Functionality**:
  - Parses MIDI files to identify chord sequences.
  - Converts raw note data to chord representations (e.g., root note + quality: Cmaj, Dm).
  - Handles multiple input formats and sources.

### 2. Transition Matrix Builder
- **Purpose**: Constructs probabilistic transition matrices from chord data.
- **Functionality**:
  - Builds first-order to nth-order Markov chains for chord transitions.
  - Calculates probabilities based on historical chord sequences.
  - Supports different complexity levels (order of Markov chain).

### 3. Harmonic Constraint Engine
- **Purpose**: Enforces musical rules to ensure harmonically valid progressions.
- **Functionality**:
  - Implements constraints like avoiding dissonant transitions (e.g., no direct augmented to diminished).
  - Applies voice leading rules for smooth chord changes.
  - Configurable constraint levels for different complexity outputs.

### 4. Chord Progression Generator
- **Purpose**: Generates chord sequences using probabilistic algorithms with constraints.
- **Functionality**:
  - Uses Markov chains to select next chords based on current state.
  - Applies randomization within bounds of harmonic constraints.
  - Controls progression length and complexity through parameters.

### 5. MIDI Exporter
- **Purpose**: Converts generated chord progressions to MIDI file format.
- **Functionality**:
  - Maps chords to MIDI note events.
  - Handles timing, velocity, and instrument assignments.
  - Generates unique filenames for each output.

## Algorithms

### Markov Chains with Constraints
- **Base Algorithm**: nth-order Markov chains where states are chords instead of individual notes.
- **Transition Selection**:
  - Calculate probabilities from transition matrix.
  - Apply constraints to filter invalid transitions.
  - Use weighted random selection from valid options.
- **Randomization**: Introduce controlled randomness by:
  - Adding noise to probabilities.
  - Allowing occasional constraint violations at lower complexity levels.
- **Harmonic Rules Integration**:
  - Circle of fifths preferences.
  - Cadence enforcement (authentic, plagal, etc.).
  - Tension-resolution patterns.

### Examples of Complex Progressions
- Simple: I-IV-V-I (basic loop)
- Medium: I-vi-IV-V with variations
- Complex: Extended progressions with secondary dominants, modulations

## Data Structures

### Chord Representation
```python
class Chord:
    root: str  # 'C', 'D', etc.
    quality: str  # 'maj', 'min', 'dim', etc.
    extensions: list  # Optional: 7, 9, etc.
```

### Transition Matrix
- First-order: `dict[Chord, dict[Chord, float]]` - probability of next chord given current.
- Higher-order: `dict[tuple[Chord, ...], dict[Chord, float]]` - for nth-order chains.

### Progression State
```python
class ProgressionState:
    chords: list[Chord]
    current_complexity: int
    constraints_active: list[str]
```

## Key Classes and Functions

### Core Classes
1. **ChordProgressionGenerator**
   - Methods:
     - `generate(length: int, complexity: int) -> list[Chord]`
     - `set_starting_chord(chord: Chord)`
     - `apply_constraints(constraints: list)`

2. **MidiExporter**
   - Methods:
     - `export_to_midi(chords: list[Chord], filename: str)`
     - `set_tempo(tempo: int)`
     - `set_instrument(instrument: int)`

3. **HarmonicConstraintChecker**
   - Methods:
     - `is_valid_transition(from_chord: Chord, to_chord: Chord) -> bool`
     - `get_constraint_violations(chord_seq: list[Chord]) -> list[str]`

4. **TransitionMatrixBuilder**
   - Methods:
     - `build_from_data(chord_sequences: list[list[Chord]])`
     - `get_next_chord_probabilities(current_state: tuple[Chord]) -> dict[Chord, float]`

### Utility Functions
- `chord_to_midi_notes(chord: Chord) -> list[int]`
- `generate_unique_filename(params: dict) -> str`
- `parse_midi_to_chords(midi_file: str) -> list[Chord]`

## Controlling Complexity and Length

### Length Control
- **Parameter**: `length` (integer) - number of chords in progression.
- **Range**: 4-32 chords (typical for musical phrases).

### Complexity Control
- **Parameter**: `complexity_level` (1-5 scale).
  - 1: First-order Markov, basic constraints (circle of fifths).
  - 2: Second-order Markov, voice leading rules.
  - 3: Third-order Markov, cadence enforcement.
  - 4: Higher-order with secondary dominants.
  - 5: Full constraints with modulation and extended chords.
- **Algorithm Adjustments**:
  - Higher complexity = higher Markov order.
  - More constraints active.
  - Reduced randomization for more predictable outputs.

### Configuration
```python
class GenerationConfig:
    length: int
    complexity: int
    key: str  # 'C', 'G', etc.
    tempo: int
    allow_modulation: bool
    randomness_factor: float  # 0.0-1.0
```

## Unique Filename Generation Logic

### Components
- Timestamp: `datetime.now().strftime("%Y%m%d_%H%M%S")`
- Parameters: Length, complexity, key, randomness factor.
- Hash: Short hash of chord sequence for uniqueness.

### Format
`chord_prog_{timestamp}_L{length}_C{complexity}_K{key}_R{randomness}_{hash}.mid`

Example: `chord_prog_20231201_143022_L8_C3_KC_R0.5_a1b2c3d4.mid`

### Implementation
```python
def generate_unique_filename(config: GenerationConfig, chord_hash: str) -> str:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"chord_prog_{timestamp}_L{config.length}_C{config.complexity}_K{config.key}_R{config.randomness_factor}_{chord_hash}.mid"
```

## Modularity and Extensibility

### Design Principles
- **Separation of Concerns**: Each component has a single responsibility.
- **Dependency Injection**: Components accept interfaces for easy testing/swapping.
- **Configuration-Driven**: All parameters externalized for flexibility.

### Extensibility Features
- **Plugin Architecture**: Constraint engines and generation algorithms as plugins.
- **Chord Type Extensions**: Easy to add new chord qualities/extensions.
- **Algorithm Variants**: Multiple Markov implementations (e.g., with temperature scaling).
- **Output Formats**: MIDI plus future formats like MusicXML.

### Interfaces
```python
class IChordGenerator:
    def generate_progression(config: GenerationConfig) -> list[Chord]

class IHarmonicConstraint:
    def check_transition(from_chord: Chord, to_chord: Chord) -> ConstraintResult

class IMidiExporter:
    def export(chords: list[Chord], config: ExportConfig) -> bytes
```

This architecture provides a solid foundation for generating musically coherent chord progressions while allowing for future enhancements and customizations.
## Scale Expansion Design

### 1. List of Proposed New Scales with Interval Patterns

Based on research of commonly used scales in music composition, the following scales/modes are proposed for addition, prioritized by usage frequency:

1. **Phrygian** (intervals: 0,1,3,5,7,8,10)
   - Commonly used in flamenco, metal, and jazz for its exotic sound
2. **Lydian** (intervals: 0,2,4,6,7,9,11)
   - Dreamy, bright mode often used in film scores and jazz
3. **Mixolydian** (intervals: 0,2,4,5,7,9,10)
   - Dominant scale, widely used in rock, blues, and folk music
4. **Locrian** (intervals: 0,1,3,5,6,8,10)
   - Unstable, tense mode used in modern classical and metal
5. **Harmonic Minor** (intervals: 0,2,3,5,7,8,11)
   - Essential for classical and world music, creates dramatic tension

These additions complete the seven diatonic modes and add the fundamental harmonic minor.

### 2. Implementation Approach

To maintain backward compatibility and avoid breaking changes:

- **Extensibility**: Add new Mode enum values without altering existing ones
- **Data-Driven Design**: Replace hard-coded intervals with a centralized dictionary
- **Modular Updates**: Update constraint systems independently
- **Graceful Degradation**: New modes fall back to existing logic where applicable

Key principles:
- No changes to existing API signatures
- Existing functionality remains unchanged
- New features are additive and optional

### 3. Integration with Existing Constraint and Generation Systems

#### Constraint Engine Integration
- **Mode-Aware Transitions**: Extend fifths_transitions dictionary for each new mode
- **Harmonic Rules**: Apply circle-of-fifths preferences adapted to each mode's unique structure
- **Constraint Levels**: New modes inherit existing complexity-based constraint activation

#### Generation System Integration
- **Scale-Degree Compatibility**: All proposed modes use 7-note scales, maintaining degree-based generation
- **Chord Quality Adaptation**: Update quality assignment logic to be mode-specific (e.g., Locrian's tonic diminished chord)
- **Transition Matrices**: Extend sample database to include mode-specific training data

#### Data Flow Integration
```
User Input → Mode Selection → Interval Lookup → Scale Construction → Constraint Application → Generation
```

### 4. Code Modifications and Architecture Updates

#### Required Changes

1. **Mode Enum Extension** (lines 21-24)
   - Add: PHRYGIAN, LYDIAN, MIXOLYDIAN, LOCRIAN, HARMONIC_MINOR

2. **Interval Dictionary Creation** (new module-level constant)
   ```python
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
   ```

3. **Key.scale_notes Refactor** (lines 37-39)
   - Replace if-else with: `return [midi_to_note(self.root_midi + i) for i in MODE_INTERVALS[self.mode]]`

4. **Constraint Updates** (lines 165-168)
   - Extend fifths_transitions for each new mode with appropriate circle-of-fifths relationships

5. **Generation Logic Updates** (lines 199-203)
   - Make chord quality assignment mode-aware using mode-specific quality mappings

6. **Argument Parser Update** (line 186)
   - Update help text: `--mode`, choices include new modes

#### Potential Refactoring Opportunities

- **ScaleUtilities Module**: Extract interval logic into dedicated utility class
- **Mode-Specific Constraints**: Create separate constraint files for each mode
- **Transition Matrix Extensions**: Add mode parameter to matrix builder for specialized training

#### Updated Architecture Diagram

```mermaid
graph TD
    A[User Configuration] --> B[Mode Selection]
    B --> C[Interval Dictionary]
    C --> D[Key Construction]
    D --> E[Scale Generation]
    E --> F[Chord Quality Assignment]
    F --> G[Harmonic Constraints]
    G --> H[Progression Generation]
    H --> I[MIDI Export]

    J[Mode-Specific Training Data] --> K[Transition Matrix Builder]
    K --> H

    L[Existing Modes] --> B
    M[New Modes] --> B
```

### Impact Assessment

#### Backward Compatibility
- ✅ Existing code continues to work unchanged
- ✅ Current API contracts maintained
- ✅ No breaking changes to file formats or outputs

#### Performance Impact
- Minimal: Dictionary lookup vs. conditional branching
- Memory: Small increase from additional enum values and dict entries

#### Testing Considerations
- Unit tests for new interval patterns
- Integration tests for mode-specific constraints
- Regression tests for existing functionality

### Migration Path

1. **Phase 1**: Add new modes and basic interval support
2. **Phase 2**: Update constraint engine for new modes
3. **Phase 3**: Enhance generation logic for mode-specific qualities
4. **Phase 4**: Add mode-specific training data and transition matrices

This design ensures seamless expansion while maintaining the robustness of the existing system.