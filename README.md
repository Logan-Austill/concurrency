# Parallel Matrix State Propagation Engine

A multi-process Python CLI tool that simulates iterative state propagation across a 2D cellular grid. Built using Python's `multiprocessing` library, the engine partitions grid workloads across worker processes to accelerate multi-step neighborhood evaluations while enforcing strict input validation and deterministic state transitions.

## Overview

The application ingests a text-based 2D matrix, maps character states (`O`, `o`, `.`, `x`, `X`) to numerical values, and executes 100 discrete simulation steps. During each step, every cell evaluates two concentric neighborhood rings (inner radius 1, outer radius 2) to compute an influence score. State transitions are determined by matching those scores against mathematical rule sets (Fibonacci numbers, prime numbers, and powers of two).

## Features

* **Parallel Workload Partitioning:** Dynamically divides matrix rows across user-defined worker processes using a persistent `multiprocessing.Pool` to minimize process-spawning overhead across simulation steps.
* **Pre-Execution Input Validation:** Verifies file existence, validates all grid characters against an allowed symbol set, and rejects jagged or malformed matrices with explicit exit codes prior to execution.
* **Deterministic State Mapping:** Uses `O(1)` hash-set lookups for mathematical condition checks and guarantees exact row reassembly after parallel execution.
* **CLI Interface:** Configurable input/output file paths and worker concurrency via `argparse`.

## Requirements

* Python 3.7+ (uses standard library modules only: `multiprocessing`, `argparse`, `os`)

## Usage

Run the simulation from the command line by specifying an input matrix file, an output destination, and an optional process count (defaults to `1`):

```bash
python matrix_propagation.py -i input_grid.txt -o output_grid.txt -p 4
```

### CLI Arguments

| Flag | Long Flag | Required | Description |
| :--- | :--- | :--- | :--- |
| `-i` | `--input` | Yes | Path to the input text file containing the initial grid. |
| `-o` | `--output` | Yes | Path where the final propagated grid will be written. |
| `-p` | `--numProcesses` | No | Number of worker processes to allocate (defaults to `1`). |

## Input Format & Validation

Input files must contain a rectangular grid composed exclusively of the following characters:

| Symbol | Internal Value | Description |
| :---: | :---: | :--- |
| `O` | `3` | High positive state |
| `o` | `1` | Low positive state |
| `.` | `0` | Neutral state |
| `x` | `-1` | Low negative state |
| `X` | `-3` | High negative state |

### Exit Codes
* `0`: Simulation completed successfully.
* `1`: Input file not found.
* `2`: Invalid character symbol detected in grid.
* `3`: Jagged matrix detected (inconsistent row lengths).
