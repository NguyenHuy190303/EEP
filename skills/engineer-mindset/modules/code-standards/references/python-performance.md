# Python performance

Python orchestrates; native engines do the heavy work. Find the bottleneck, move only that work to
the engine built for it, and stop when the target is met. The repository's stack, lockfile and
measured baseline win: a new accelerator is a dependency (`eep:toolchain`) and needs a benchmark
that pays for its build and maintenance cost.

## Measure first

- **Name the target before changing code**: throughput (jobs/s, requests/s, tokens/s), latency
  p50/p95/p99 with queue wait separated, resources (CPU, RAM, GPU, VRAM, memory bandwidth), cost
  per job, or scalability (how latency and throughput hold as concurrency rises). Fix the pass line before the run; a performance report follows
  [evidence gates](../../../references/evidence-gates.md#performance-and-capacity-claims).
- **Price the share first.** A request that spends 200 ms in model inference and 2 ms in Python
  gains under 1 ms from a 2× faster Python layer; batching, serving or queueing is where the time
  is. Take the share from an end-to-end span breakdown on the user-facing path.
- Profile on representative data and the deployed runtime. Report cold start and steady state
  separately whenever a JIT, compiler, cache or warm pool is involved.

| Question | Tool |
|---|---|
| CPU hot functions, attach to a live process | `python -m profiling.sampling run` / `attach <PID>` (3.15+, `--flamegraph`), `py-spy` |
| Allocations and leaks, native frames included | `memray run --native` |
| Function or line timing on a reproducer | `cProfile`, `line_profiler` |
| GPU kernels, CPU/GPU timeline | `torch.profiler`, Nsight Systems |
| Tail latency on the request path | OpenTelemetry spans and metrics |
| Database time | Query logs, `EXPLAIN ANALYZE` |
| Native thread pools (BLAS, OpenMP) | `python -m threadpoolctl -i numpy` |
| Regression guard | `pytest-benchmark`, `pyperformance` for interpreter changes |
| Slow start-up | `python -X importtime` |

```bash
python -m profiling.sampling run --flamegraph -o cpu.html worker.py   # 3.15+
python -m profiling.sampling attach <PID>
memray run --native worker.py
python -X importtime -c "import app" 2> imports.log
```

## Order of work

1. **Algorithm and workload**: batch, cut round trips and repeated work
   ([caching and resources](caching-and-resources.md)).
2. **Data representation and movement**: columnar formats, fewer copies, streaming, locality.
3. **Native execution**: NumPy, Polars, DuckDB, library kernels; then Numba.
4. **Concurrency and scheduling**: the execution model below, bounded pools, backpressure.
5. **Runtime specialization**: experimental JIT, free-threaded build, Cython or PyO3/Rust, custom
   GPU kernels.

Each later step costs more to build and maintain; take it only when the earlier ones leave the
target unmet and a profiler names the remaining hotspot.

## Dependency tiers

| Tier | Contents | Add when |
|---|---|---|
| Baseline | The repository's CPython and tooling (uv, its configured linters, pytest), OpenTelemetry, profilers | Every service; tooling speeds development, not runtime |
| Workload accelerators | uvloop, msgspec, NumPy, Numba, Polars, DuckDB, PyArrow, GPU runtimes | The workload needs it and a baseline benchmark exists |
| Specialized execution | Free-threaded build, experimental JIT, Granian, Cython, PyO3/Rust, Triton | A profiled bottleneck remains and the gain pays the integration and maintenance cost |

## Execution model

| Workload | Model |
|---|---|
| Many network calls (LLM APIs, HTTP, DB) | `asyncio` with a semaphore bound and timeout budget |
| Blocking I/O library inside async code | `asyncio.to_thread` or a bounded `ThreadPoolExecutor` |
| Native code that releases the GIL (NumPy, PyTorch, most codecs) | Threads |
| Pure-Python CPU work | `ProcessPoolExecutor`; a free-threaded build only after the checks below |
| Isolated CPU workers in one process | `concurrent.futures.InterpreterPoolExecutor` (3.14+): no shared mutable objects; arguments and results are pickled |
| Many nodes | Ray or Dask, when one machine is measured as insufficient |

- **Large arrays between processes** cost a pickle and a copy each way. Pass shared memory,
  `np.memmap` files or Arrow buffers, or move the work to the data.
- **Oversubscription.** N worker processes × a BLAS or OpenMP pool each can exceed the CPU quota
  (the container limit, not the host core count). Cap each pool with `threadpoolctl` or
  `OMP_NUM_THREADS`/`OPENBLAS_NUM_THREADS`/`MKL_NUM_THREADS` and benchmark at the real quota.

## CPU-bound code

| Option | Fits | Price |
|---|---|---|
| NumPy / SciPy | Vectors, matrices, FFT, signal processing | Loops over Python objects stay slow |
| Numba `@njit` (`parallel=True`, `prange`) | Numeric loops with branches that vectorize badly | Numeric types only; support for a new CPython or NumPy lands after their release |
| Cython | Typed loops, C interop | Compile step in build and CI |
| PyO3 + Rust | Parsers, custom kernels, heavy pure-CPU stages | FFI, Rust toolchain, wheel builds |
| PyPy | Pure-Python object-heavy code with few native deps | C-extension compatibility; trails CPython language versions |

Benchmark a Numba kernel against the vectorized NumPy version; JIT compilation is not faster by
default, and `cache=True` only removes the compile cost after the first run.

## I/O, HTTP and databases

- One client and connection pool per process, created at startup and injected
  ([object design](object-design.md#responsibility-and-collaboration)); persistent connections;
  bounded concurrency; a deadline that propagates
  ([reliability](reliability-observability.md)).
- FastAPI 0.130+ serializes a declared return type or `response_model` straight to JSON bytes
  through Pydantic, and `ORJSONResponse`/`UJSONResponse` are deprecated since 0.131. Declare the
  response model; a custom response class is no longer the fast path.
- Uvicorn's default `--loop auto` uses uvloop when it is importable (`uvicorn[standard]` installs it
  except on Windows and PyPy); check before adding it by hand.
- Compare an alternative server (Granian) only end to end on the real app; a faster HTTP parser
  rarely moves a request dominated by I/O or inference.
- Databases: fewer round trips, no N+1 queries, the right index, batched writes. Bulk-load
  PostgreSQL with `COPY` (`cursor.copy()` in psycopg 3), not row-by-row `INSERT`.

## Data processing

- Polars lazy (`pl.scan_parquet(...)` → `filter`/`select` → `collect(engine="streaming")`) or DuckDB SQL over
  Parquet and `hf://` paths; Arrow between tools. Read in place at a pinned revision
  ([caching and resources](caching-and-resources.md#source-of-truth-first)).
- In Polars 2.x the default lazy engine is streaming and joins and `group_by` no longer keep row
  order; sort explicitly where order matters.
- Keep work in native expressions so projection and predicate pushdown apply. A Python UDF per row
  runs at interpreter speed and blocks the optimizer.

## Serialization and objects

| Case | Choice |
|---|---|
| Public API and LLM output contracts | Pydantic v2, `model_validate_json` on raw bytes |
| Internal hot-path messages, after a benchmark on the real schema | `msgspec.Struct`; maintainer bandwidth has been thin, so the gain must pay for the dependency |
| High-throughput binary messages between your own services | `msgspec.msgpack`, under the same benchmark rule |
| General JSON encode/decode | `orjson` |
| Large tabular data | Arrow / Parquet |
| Binary buffers | `memoryview`, NumPy views |

Keep Pydantic at the boundary ([object design](object-design.md#pydantic-models)); change an internal
path only where a profile shows validation or encoding as the cost.

## Memory and start-up

- Stream instead of materializing: iterate files, query results and datasets in batches
  (`itertools.batched`, 3.12+) rather than loading everything into a list.
- Many small objects: `__slots__` or `@dataclass(slots=True)` cut per-object memory.
- Workers forked from a preloaded parent (model, app): call `gc.freeze()` before the fork so the
  collector does not touch inherited objects and copy-on-write pages stay shared.
- Slow start-up: find the cost with `python -X importtime`, then import heavy libraries where they
  are used, or with `lazy import` (3.15, PEP 810).

## Background jobs

- Give CPU-, I/O- and GPU-heavy jobs separate pools so one kind cannot starve the others.
- Celery with long tasks: `worker_prefetch_multiplier = 1`, so one worker does not hold jobs an idle
  worker could run. `task_acks_late = True` redelivers after a crash, so the task must be idempotent.
- Inside one process, `asyncio.Queue` or a bounded executor is simpler than a broker; add a durable
  queue when jobs must survive a restart or spread across machines.

## GPU training and inference

- Training: BF16/AMP, `torch.compile`, PyTorch SDPA attention, DDP or FSDP across GPUs.
- `torch.compile` pays a compile cost and recompiles when shapes change; graph breaks remove the
  gain. Measure cold start, steady state and the shape distribution you serve.
- The DataLoader is part of the GPU pipeline: `num_workers`, `pin_memory=True`,
  `persistent_workers=True`, `non_blocking=True` copies. An idle GPU behind the loader is a data
  problem, not a model problem.
- Inference: ONNX Runtime or TensorRT when the model exports cleanly; vLLM or SGLang for LLM serving
  (continuous batching, KV-cache management). Triton or CUDA kernels only with profiler evidence.
- Capacity under load: [reliability diagnostics](../../../references/reliability-diagnostics.md).

## Runtime choice

Checked against python.org documentation on 2026-11-02; re-check before quoting numbers.

- Standard CPython is the control. Move a production runtime to a new minor version only after its
  native dependencies (PyTorch, CUDA wheels, NumPy, Numba) ship for it.
- **Experimental JIT (3.15)** is absent from standard builds (`--enable-experimental-jit` at build
  time; `PYTHON_JIT` toggles it). CPython reports a 7–8% geometric mean gain on pyperformance on
  x86-64 Linux, with single benchmarks from about 15% slower to over 2× faster: an A/B candidate.
- **Free-threaded build** (`3.14t`, supported since 3.14 by PEP 779) runs threads without the GIL
  and costs a few percent single-threaded. Importing a C extension not marked free-thread-safe turns
  the GIL back on with a warning. Check every native dependency and the thread safety of shared
  state before relying on it.

## Done when

The bottleneck is named with profiler output; before and after come from the same scenario, data and
runtime; the changed code's share of end-to-end time is stated; cold and steady state are separate
where they differ; and any new dependency carries the benchmark that justified it.
