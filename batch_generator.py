import subprocess

# List of parameter combinations for diverse chord progressions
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

print(f"Starting batch generation of {len(combinations)} chord progressions...")

for i, (key, mode, length, complexity, randomness) in enumerate(combinations, 1):
    print(f"Generating progression {i}/{len(combinations)}: Key={key}, Mode={mode}, Length={length}, Complexity={complexity}, Randomness={randomness}")
    result = subprocess.run([
        'python', 'chord_progression_generator.py',
        '--key', key,
        '--mode', mode,
        '--length', str(length),
        '--complexity', str(complexity),
        '--randomness', str(randomness)
    ], capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error in generation {i}: {result.stderr}")
    else:
        print(f"Success: {result.stdout.strip()}")

print("Batch generation complete.")