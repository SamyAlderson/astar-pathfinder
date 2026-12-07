# astar-pathfinder

[![GitHub license](https://img.shields.io/github/license/samyalderson/astar-pathfinder)](LICENSE)  
[![GitHub stars](https://img.shields.io/github/stars/samyalderson/astar-pathfinder?style=flat)](https://github.com/samyalderson/astar-pathfinder/stargazers)  
[![GitHub issues](https://img.shields.io/github/issues/samyalderson/astar-pathfinder)](https://github.com/samyalderson/astar-pathfinder/issues)  
[![npm version](https://img.shields.io/npm/v/astar-pathfinder.svg)](https://www.npmjs.com/package/astar-pathfinder)  
[![Build Status](https://github.com/samyalderson/astar-pathfinder/actions/workflows/ci.yml/badge.svg)](https://github.com/samyalderson/astar-pathfinder/actions)  
[![Coverage Status](https://img.shields.io/codecov/c/github/samyalderson/astar-pathfinder)](https://codecov.io/gh/samyalderson/astar-pathfinder)

A lightweight, dependency‑free implementation of the A\* path‑finding algorithm for JavaScript/TypeScript projects.  
The library ships with thorough documentation, clear usage examples, and a test suite that guarantees correctness.

---

## Table of Contents

- [Features](#features)  
- [Installation](#installation)  
- [Quick Start](#quick-start)  
- [API Overview](#api-overview)  
- [Architecture](#architecture)  
- [Testing](#testing)  
- [Contribution Guidelines](#contribution-guidelines)  
- [License](#license)  
- [Contact & Support](#contact--support)  

---

## Features

- **Improved documentation** – exhaustive JSDoc comments and a searchable API reference.  
- **Better examples** – ready‑to‑run snippets for grid‑based, weighted, and dynamic environments.  
- **Clear usage** – intuitive TypeScript typings, zero‑runtime dependencies.  
- **Customizable heuristics** – plug‑in your own distance functions.  
- **Performance‑oriented** – optimized open‑list handling with a binary heap.  

---

## Installation

```bash
# Using npm
npm install astar-pathfinder

# Using yarn
yarn add astar-pathfinder

# Using pnpm
pnpm add astar-pathfinder
```

The package works in Node.js (>=14) and modern browsers. No additional polyfills are required.

---

## Quick Start

```ts
import { AStar, GridNode } from 'astar-pathfinder';

// 1️⃣ Define a grid (2‑D array of walkable / blocked cells)
const matrix = [
  [0, 0, 0, 0],
  [1, 1, 0, 1],
  [0, 0, 0, 0],
  [0, 1, 1, 0],
];

// 2️⃣ Create nodes from the matrix
const nodes: GridNode[][] = matrix.map((row, y) =>
  row.map((walkable, x) => new GridNode(x, y, walkable === 0))
);

// 3️⃣ Instantiate the algorithm
const astar = new AStar({
  heuristic: AStar.manhattan, // built‑in heuristic, can be replaced
  diagonalAllowed: false,
});

// 4️⃣ Find a path
const start = nodes[0][0]; // top‑left corner
const goal  = nodes[3][3]; // bottom‑right corner

const path = astar.findPath(start, goal, nodes);

if (path) {
  console.log('Path found:', path.map(p => `(${p.x},${p.y})`).join(' → '));
} else {
  console.log('No path could be found.');
}
```

**Result**

```
Path found: (0,0) → (1,0) → (2,0) → (2,1) → (2,2) → (3,2) → (3,3)
```

### Advanced Example – Weighted Tiles & Diagonal Moves

```ts
import { AStar, GridNode } from 'astar-pathfinder';

const matrix = [
  [1, 2, 1],
  [1, 5, 1],
  [1, 1, 1],
];

// Create nodes with custom movement costs
const nodes = matrix.map((row, y) =>
  row.map((cost, x) => new GridNode(x, y, true, cost))
);

const astar = new AStar({
  heuristic: AStar.euclidean,
  diagonalAllowed: true,
});

const path = astar.findPath(nodes[0][0], nodes[2][2], nodes);
console.log(path?.map(p => p.cost));
```

---

## API Overview

| Class / Function | Description |
|------------------|-------------|
| `AStar` | Core engine. Accepts configuration options (`heuristic`, `diagonalAllowed`, `maxIterations`). |
| `AStar.findPath(start, goal, grid)` | Returns an ordered array of `GridNode` objects representing the optimal path, or `null` if none exists. |
| `AStar.manhattan(a, b)` | Built‑in Manhattan distance heuristic (default for orthogonal movement). |
| `AStar.euclidean(a, b)` | Euclidean distance (useful for diagonal movement). |
| `GridNode` | Represents a single cell. Properties: `x`, `y`, `walkable`, `cost` (default = 1). |
| `BinaryHeap` (internal) | Efficient priority‑queue used for the open list. Not part of the public API but documented for contributors. |

Full API reference can be generated locally with:

```bash
npm run docs
```

The generated docs are also hosted on GitHub Pages at `https://samyalderson.github.io/astar-pathfinder/`.

---

## Architecture

```
src/
├─ core/
│   └─ AStar.ts          ← Main algorithm implementation
├─ structures/
│   ├─ GridNode.ts       ← Node definition & helpers
│   └─ BinaryHeap.ts     ← Generic binary heap (open list)
├─ heuristics/
│   ├─ manhattan.ts
│   └─ euclidean.ts
├─ utils/
│   └─ helpers.ts        ← Miscellaneous utilities
└─ index.ts              ← Public entry point (re‑exports)
```

* **Separation of concerns** – The algorithm (`AStar`) does not depend on a specific grid implementation; any object that satisfies the `INode` interface can be used.  
* **Extensibility** – Custom heuristics or node types can be injected without touching the core.  
* **Testing** – All public methods are covered by unit tests (see `tests/`).  

---

## Testing

The project uses **Jest** as the test runner.

```bash
# Run the full test suite
npm test

# Run with coverage report
npm run test:coverage
```

Continuous Integration runs the test suite on every push and pull request, ensuring that coverage never drops below 90 %.

---

## Contribution Guidelines

Contributions are welcome! Please follow these steps:

1. **Fork** the repository and **clone** your fork.  
2. **Create a feature branch**: `git checkout -b feat/your-feature`.  
3. **Install dependencies**: `npm install`.  
4. **Make your changes**. Keep code style consistent (ESLint + Prettier).  
5. **Add or update tests** to cover new functionality.  
6. **Run the test suite** and ensure all checks pass.  
7. **Commit** with a clear message and **push** to your fork.  
8. **Open a Pull Request** against `main`.  

### Code Style

- Use **TypeScript** (strict mode enabled).  
- Follow the existing naming conventions (`PascalCase` for classes, `camelCase` for functions/variables).  
- Run `npm run lint` before committing.  

### Review Process

- PRs will be reviewed by at least one maintainer.  
- Automated CI checks (lint, tests, coverage) must pass.  
- Once approved, the PR will be merged and a new version will be published.

---

## License

`astar-pathfinder` is released under the **MIT License**. See the full license text in the [LICENSE](LICENSE) file.

```
MIT License

Copyright (c) 2024 Samy Alderson

Permission is hereby granted, free of charge, to any person obtaining a copy...
```

---

## Contact & Support

- **Author**: Samy Alderson – [GitHub](https://github.com/samyalderson) • [Twitter](https://twitter.com/samyalderson)  
- **Issues**: Please open a GitHub Issue for bugs or feature requests.  
- **Discussions**: Join the repository's Discussions tab for usage questions and community ideas.

Happy path‑finding! 🚀