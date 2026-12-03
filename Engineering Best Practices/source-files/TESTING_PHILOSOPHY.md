# TESTING_PHILOSOPHY.md

## Philosophy

We aim for **correctness, reliability, security, and performance** through a combination of automated testing, formal verification, and continuous benchmarking.

Inspired by mature open-source projects including **SQLite, PostgreSQL, Vim, Linux, LLVM, Git, RocksDB, CPython, curl, and HACL\***.

### Core principles

- **Test behavior, not implementation details.**
- **Prove what we can; test what we cannot.**
- Every discovered bug should become a permanent regression test.
- Prefer deterministic, isolated, reproducible tests.
- Test failure paths as rigorously as success paths.
- Use multiple independent techniques to catch different bug classes.
- Measure performance continuously, not just before release.
- Keep fast tests fast and run expensive tests separately.

## 1. Core test types

| Test type | Purpose | Inspired by |
|---|---|---|
| **Unit** | Verify individual functions and components. | CPython, Git |
| **Integration** | Verify components work correctly together. | PostgreSQL, Chromium |
| **End-to-end** | Verify complete user workflows. | Chromium, Kubernetes |
| **Regression** | Prevent previously fixed bugs from returning. | Vim, Git, LLVM |
| **Boundary / Edge Case** | Exercise limits, empty inputs, invalid inputs, and unusual conditions. | SQLite, CPython |
| **Property-based** | Generate many inputs and verify general invariants. | QuickCheck, Hypothesis |
| **Differential** | Compare outputs against independent implementations. | SQLite, SQLancer, GCC/LLVM |
| **Metamorphic** | Check that equivalent transformations preserve expected relationships. | SQLancer, DuckDB |
| **Model-based** | Compare actual behavior against a simplified reference state machine. | etcd, database testing |
| **Fuzz** | Generate unexpected inputs to discover crashes and correctness bugs. | SQLite, Chromium, Linux |
| **Mutation** | Introduce deliberate defects to measure test effectiveness. | LLVM ecosystem, mutation-testing frameworks |
| **Snapshot / Golden** | Compare outputs against approved reference results. | LLVM, Vim, FFmpeg |

## 2. Isolation and test infrastructure

| Technique | Purpose | Inspired by |
|---|---|---|
| **Mocks** | Verify expected interactions with dependencies. | Python unittest.mock |
| **Stubs** | Provide predetermined dependency responses. | xUnit testing |
| **Fakes** | Replace dependencies with simplified working implementations. | SQLite in-memory testing, xUnit |
| **Spies** | Record calls and interactions for verification. | xUnit testing |
| **Fixtures** | Establish consistent initial test data and state. | pytest, PostgreSQL |
| **Dependency Injection** | Make dependencies replaceable and testable. | Large-scale application testing |
| **Hermetic Tests** | Eliminate uncontrolled external dependencies. | Chromium, Bazel |
| **Deterministic Replay** | Reproduce failures using saved inputs, seeds, and execution traces. | Distributed-systems testing |

## 3. Reliability and systems testing

| Test type | Purpose | Inspired by |
|---|---|---|
| **Fault Injection** | Deliberately fail allocations, disk operations, or network requests. | SQLite, curl |
| **Crash Recovery** | Verify state remains recoverable after unexpected termination. | PostgreSQL, RocksDB |
| **Concurrency** | Detect races, deadlocks, and incorrect interleavings. | Linux, Go, OpenJDK |
| **Consistency** | Verify transactional, serializability, or linearizability guarantees. | PostgreSQL, etcd |
| **Stress** | Push beyond normal operating limits. | RocksDB, Linux |
| **Soak** | Run sustained workloads to uncover leaks and cumulative failures. | RocksDB, Kafka |
| **Memory Safety** | Detect invalid memory access, leaks, and undefined behavior. | LLVM Sanitizers, Linux |
| **Security** | Test input handling, permissions, vulnerabilities, and trust boundaries. | Chromium, OpenSSL |

## 4. Formal verification and code generation

| Technique | Purpose | Inspired by |
|---|---|---|
| **Formal Proofs** | Mathematically verify specified properties and invariants. | Lean, mathlib |
| **Refinement Proofs** | Prove an implementation conforms to an abstract specification. | CompCert, formal methods |
| **Translation Validation** | Verify that generated or optimized code preserves source behavior. | Compiler verification research |
| **Cross-Language Differential** | Compare source and generated implementations on identical inputs. | HACL*, compiler testing |
| **Proof Auditing** | Review axioms, assumptions, trusted dependencies, and incomplete proofs. | Lean, CompCert |
| **FFI / ABI Testing** | Verify cross-language boundaries, layouts, calling conventions, and ownership. | Lean/C interoperability, systems projects |

**Rule:** A proof of source code does not automatically establish correctness of generated C/Rust. The translation boundary must be justified through verification or independently tested.

## 5. Performance and compatibility

| Test type | Purpose | Inspired by |
|---|---|---|
| **Microbenchmarks** | Measure individual operations and algorithms. | SQLite speedtest1, Go |
| **Macrobenchmarks** | Measure realistic complete workloads. | PostgreSQL pgbench, RocksDB db_bench |
| **Performance Regression** | Detect speed or resource degradation between revisions. | LLVM, Chromium |
| **Scalability** | Measure behavior as workload, CPU count, or concurrency increases. | PostgreSQL, RocksDB |
| **Resource Usage** | Track memory, CPU, allocations, I/O, and startup costs. | Linux, Chromium |
| **Compatibility** | Verify behavior across operating systems, architectures, and compilers. | SQLite, curl, CPython |
| **Protocol / Standards Conformance** | Verify compliance with externally specified behavior. | OpenSSL, Chromium |

## 6. Test quality requirements

- Every test must have a clear assertion or correctness oracle.
- Every failure must report enough information to reproduce it.
- Randomized tests must record seeds and relevant configurations.
- Tests must be independent and safe to run in arbitrary order.
- Bugs discovered through fuzzing or production failures must become regression tests.
- Use coverage to identify gaps, not as the sole measure of quality.
- Use mutation testing to evaluate whether assertions actually detect defects.
- Quarantine and investigate flaky tests; do not silently ignore them.
- Performance comparisons must use controlled environments and repeated measurements.

## 7. Recommended test execution stages (sample)

| Stage | Frequency | Tests |
|---|---|---|
| **Developer loop** | Every change | Unit, focused regression, Lean proofs, lint/type checks |
| **Pull request** | Every PR | Unit, integration, property-based, differential, sanitizers |
| **Nightly** | Daily | Fuzzing, broad compatibility matrix, mutation samples, benchmarks |
| **Deep validation** | Weekly | Fault injection, crash recovery, concurrency, stress, extended fuzzing |
| **Release qualification** | Before release | Complete regression suite, security, compatibility, proof audit, performance, soak |

### Release requirements

A release should not proceed unless:

- All required correctness and regression tests pass.
- Formal proof checks pass where applicable.
- No unresolved critical memory-safety or security failures remain.
- Recovery and fault-injection requirements are satisfied.
- Compatibility requirements are met.
- Performance regressions are reviewed and accepted or fixed.
- Results and reproducible failure artifacts are retained.

## 8. Reference projects

- **SQLite:** SQL correctness, exhaustive fault simulation, fuzzing.
- **PostgreSQL:** SQL semantics, transactions, isolation, recovery.
- **Vim:** Stateful editing, scripting, regression testing.
- **Linux:** Concurrency, sanitizers, fault injection.
- **LLVM/GCC:** Compiler correctness, regression and optimization testing.
- **Git:** Data integrity, deterministic regression testing.
- **RocksDB:** Storage stress, recovery, performance.
- **curl:** Protocol testing, systematic failure injection.
- **CPython:** Language correctness, portability, regression testing.
- **Chromium:** Integration, fuzzing, cross-platform validation.
- **etcd:** Distributed consistency, concurrency, failure recovery.
- **Lean / HACL\* / CompCert:** Formal verification and verified compilation.

---

**Guiding principle:**

> Test with examples. Explore with generated inputs. Compare against independent implementations. Inject failures. Prove critical invariants. Measure performance. Preserve every discovered bug as a permanent regression test.

