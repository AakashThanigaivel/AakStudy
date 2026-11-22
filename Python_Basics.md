# Python Basics to AI Web Services — Interview Guide

> Scope: fundamental Python from basic to mid-level, plus FastAPI, Flask, async, streaming, and service patterns used for ML/AI production workloads.

---

## 1. Python Foundations

### Q1. How are Python variables typed?

**Answer:** Python uses dynamic typing. A variable is a name referring to an object, and its type is checked at runtime. You may add static type hints for tools and documentation.

```python
x = 10       # int
x = "ten"    # now a str
```

### Q2. What are Python's basic built-in types?

**Answer:** Common types include `int`, `float`, `bool`, `str`, `bytes`, `list`, `tuple`, `dict`, `set`, `frozenset`, `NoneType`, and `range`.

Use `isinstance(value, str)` for type checks and avoid identity checks for primitive values.

### Q3. What is the difference between `is` and `==`?

**Answer:** `==` compares values. `is` compares object identity. For Optional values, use `is None`; for model objects, use `==` when value equality is intended.

### Q4. What is mutability?

**Answer:** Mutable objects can change their contents; immutable objects cannot. Lists and dictionaries are mutable; strings, tuples, frozen sets, numbers, and bytes are immutable.

Mutable default arguments are a common bug:

```python
def bad(items=[]):       # shared across calls
    items.append("x")

def good(items=None):
    items = [] if items is None else items
```

### Q5. What is the difference between a list and a tuple?

**Answer:** Lists are mutable and commonly used for variable collections. Tuples are immutable and suitable for fixed records or keys. Tuples may be more memory efficient and enforce accidental mutation prevention.

### Q6. What is the difference between a set and a frozenset?

**Answer:** Both store unique hashable values. Sets are mutable; frozensets are immutable and can be dictionary keys or set members.

### Q7. How do dictionaries work?

**Answer:** Dictionaries map immutable hashable keys to values. Keys are unique; values may be mutable. Lookup is usually average O(1).

```python
model_config = {"name": "classifier", "version": 3}
model_config.get("threshold", 0.5)
```

### Q8. What is a hashable object?

**Answer:** A hashable object has a stable hash and equality behavior. `float("nan")`, mutable custom objects, lists, and dictionaries are potential pitfalls. All elements of a set must be hashable.

### Q9. What is list slicing?

**Answer:** A slice follows `[start:stop:step]`; stop is excluded.

```python
values = [0, 1, 2, 3, 4]
values[1:4]       # [1, 2, 3]
values[::-1]      # reverse
```

### Q10. What is unpacking?

**Answer:** Unpacking assigns sequence elements to variables. Star syntax collects remaining values.

```python
first, *middle, last = [1, 2, 3, 4]
record = ("text", 10)
text, count = record
```

### Q11. What are truthy and falsy values?

**Answer:** Falsy values include `None`, `False`, zero values, empty strings, empty containers, and objects implementing false boolean behavior. Prefer explicit checks for numeric thresholds and Optional values.

```python
if score is not None:
    ...
```

### Q12. What is the walrus operator?

**Answer:** `:=` assigns a value as part of an expression.

```python
if (match := pattern.search(text)):
    print(match.group())
```

Use it only when it improves clarity.

### Q13. What is short-circuit evaluation?

**Answer:** Python may stop evaluating a boolean expression once the result is known. This can guard against invalid operations:

```python
if value is not None and value > 0:
    ...
```

It also means later expressions may not execute.

### Q14. What is the difference between `for` and `while`?

**Answer:** `for` iterates over an iterable with a known set or finite sequence. `while` repeats while a condition holds and is common for polling or event loops. Avoid while loops that cannot make progress.

### Q15. What does `break`, `continue`, and `pass` do?

**Answer:** `break` exits a loop, `continue` skips to the next iteration, and `pass` is a syntactic no-op. Pass may be used temporarily or as an abstract implementation placeholder.

### Q16. What is a conditional expression?

**Answer:** It is an inline if/else expression:

```python
status = "positive" if probability >= 0.5 else "negative"
```

### Q17. What is function scope?

**Answer:** Python resolves names in local, enclosing, global, and built-in scopes—LEGB. Use `global` rarely and `nonlocal` when a nested function intentionally updates an enclosing binding.

### Q18. What are positional, keyword, and variadic arguments?

**Answer:**

```python
def predict(text, *, threshold=0.5, model=None):
    ...
```

- Positional arguments bind by position.
- Keyword-only arguments follow `*`.
- `*args` collects extra positional arguments.
- `**kwargs` collects extra keyword arguments.

Prefer explicit keyword-only options for stable APIs.

### Q19. What is the difference between `*args` and `**kwargs`?

**Answer:** `*args` is a tuple of extra positional arguments. `**kwargs` is a dictionary of extra keyword arguments. Validate and document both when writing public wrappers.

### Q20. What is a lambda function?

**Answer:** A lambda is a small unnamed function:

```python
sorted(records, key=lambda r: r["score"], reverse=True)
```

Use named functions when logic is complex or reused.

### Q21. What is a higher-order function?

**Answer:** It accepts or returns a function. `map`, `filter`, `sorted(..., key=...)`, decorators, and callbacks are examples.

### Q22. What is a closure?

**Answer:** A closure is a function that retains variables from an enclosing scope:

```python
def threshold_adder(threshold):
    def classify(score):
        return score >= threshold
    return classify
```

Closures are useful for configuration, though mutable state should be carefully controlled.

### Q23. What is a Python module?

**Answer:** A module is a `.py` file containing definitions. A package is a directory of modules with `__init__.py` on traditional layouts. Imports should be explicit and avoid circular dependencies.

### Q24. What happens during `import`?

**Answer:** Python finds, compiles/caches, and executes a module, then stores it in `sys.modules`. Cyclic imports can return partially initialized modules. Importing heavy ML models at module import time can slow application startup.

---

## 2. Strings, Collections, and Comprehensions

### Q25. Are Python strings mutable?

**Answer:** No. Operations create new strings. Joining a list with `''.join(parts)` is normally preferable to repeated concatenation in a loop.

### Q26. How do you split and join strings?

**Answer:**

```python
parts = "a,b,c".split(",")
joined = ",".join(parts)
```

Use `partition`, `rsplit`, or regex for more specific parsing.

### Q27. What is f-string formatting?

**Answer:** F-strings evaluate expressions and format output clearly:

```python
message = f"Latency: {latency_ms:.2f} ms"
```

Avoid untrusted/dynamic f-string expressions in security-sensitive code.

### Q28. What are list comprehensions?

**Answer:** They build lists from iterations:

```python
scores = [item["score"] for item in records if item["valid"]]
```

Use loops when the logic is complex or exceptions need custom handling.

### Q29. What are dictionary and set comprehensions?

**Answer:**

```python
score_by_id = {row["id"]: row["score"] for row in rows}
unique_labels = {row["label"] for row in rows}
```

Avoid silently overwriting duplicate keys in a dict comprehension.

### Q30. What is the difference between `map` and a comprehension?

**Answer:** Both apply a function, but comprehensions are often easier to read and support filtering directly. `map` is lazy and useful for large pipelines.

### Q31. What is `enumerate`?

**Answer:** It yields index and value:

```python
for index, item in enumerate(items):
    ...
```

### Q32. What is `zip`?

**Answer:** `zip` iterates across several iterables in parallel. It stops at the shortest iterable.

```python
for prompt, response in zip(prompts, responses):
    ...
```

Use `zip(..., strict=True)` on Python 3.10+ when equal lengths are required.

### Q33. What is shallow versus deep copy?

**Answer:** A shallow copy copies container structure but retains nested references. A deep copy recursively duplicates nested objects.

```python
import copy

shallow = copy.copy(original)
deep = copy.deepcopy(original)
```

Deep copies may be expensive for large model objects.

### Q34. How do you merge dictionaries?

**Answer:** `{**first, **second}` and `dict.update(second)` work. The latter mutates; later values overwrite earlier values.

### Q35. How do you count values efficiently?

**Answer:** Use `collections.Counter`:

```python
from collections import Counter

counts = Counter(labels)
```

### Q36. What is `defaultdict`?

**Answer:** It provides a default value factory for missing keys:

```python
from collections import defaultdict

groups = defaultdict(list)
groups["fraud"].append(record)
```

### Q37. What is `namedtuple` versus a dataclass?

**Answer:** `namedtuple` is a lightweight immutable tuple with named fields. Dataclasses provide clearer mutable/immutable data models and validation/representation options.

---

## 3. Iterators, Generators, and Files

### Q38. What is the difference between an iterable and an iterator?

**Answer:** An iterable can return an iterator through `iter()`. An iterator implements `__iter__` and `__next__`. Iterators are consumed once.

### Q39. What is a generator?

**Answer:** A generator is a lazily evaluated function using `yield`:

```python
def read_batches(rows, size):
    batch = []
    for row in rows:
        batch.append(row)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:
        yield batch
```

### Q40. What is a generator expression?

**Answer:** It creates a lazy iterator:

```python
total = sum(item["score"] for item in records)
```

### Q41. What is `yield from`?

**Answer:** It delegates iteration to another generator or iterable and is useful for nested traversal.

### Q42. Why use context managers?

**Answer:** Context managers guarantee cleanup through `__enter__` and `__exit__`, or `@contextmanager`.

```python
with open("requests.jsonl", encoding="utf-8") as file:
    for line in file:
        ...
```

### Q43. How do you read JSONL?

**Answer:**

```python
import json

with open("data.jsonl", encoding="utf-8") as file:
    records = [json.loads(line) for line in file if line.strip()]
```

For large files, stream line by line rather than loading the complete file.

### Q44. How do you handle file encoding safely?

**Answer:** Specify `encoding="utf-8"` and handle malformed text explicitly. For binary model artifacts use `rb`/`wb`.

### Q45. What is a CSV dialect issue?

**Answer:** CSV files differ in delimiter, quoting, newline, and encoding. Use `csv.DictReader` or Pandas only after inspecting the source.

### Q46. What is `pathlib`?

**Answer:** `pathlib.Path` provides cross-platform file operations and composable paths:

```python
from pathlib import Path

path = Path("artifacts") / "model.pkl"
```

### Q47. What is lazy evaluation and why does it matter?

**Answer:** Lazy evaluation defers work until a value is consumed, reducing memory and enabling pipelines. It can also delay errors and hold resources open. Convert to a concrete collection only when needed.

---

## 4. Functions and Functional Python

### Q48. What is `*args` and `**kwargs` with annotations?

**Answer:**

```python
def predict_many(texts: list[str], **options: object) -> list[dict]:
    ...
```

The base `object` type is broad; TypedDict or Pydantic models are clearer for structured options.

### Q49. What are decorators?

**Answer:** A decorator wraps a function or class:

```python
import functools

def timed(func):
    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        return await func(*args, **kwargs)
    return wrapper
```

Preserve metadata and avoid changing async/sync behavior unexpectedly.

### Q50. What are partial functions?

**Answer:** `functools.partial` prebinds arguments:

```python
from functools import partial

classify_high_risk = partial(classify, threshold=0.9)
```

### Q51. What is `functools.cache`?

**Answer:** It caches return values by call arguments. It is suitable for deterministic pure functions and bounded memory needs. Production caches require size limits and invalidation.

### Q52. What is `lru_cache`?

**Answer:** `lru_cache(maxsize=...)` caches recent results and evicts least-recently-used entries. It is thread-safe but unsuitable for unbounded or context-sensitive values.

### Q53. What is recursion and recursion limit?

**Answer:** Recursion calls a function from itself until a base case. Python has a limit to prevent stack overflow. Many recursive designs should use iterative traversal or dynamic programming.

### Q54. What is memoization?

**Answer:** Memoization stores results of expensive function calls. It is effective for overlapping subproblems or deterministic preprocessing; invalidation and memory use still matter.

---

## 5. Exceptions and Logging

### Q55. How does exception handling work?

**Answer:**

```python
try:
    response = call_model()
except TimeoutError:
    retry_or_fallback()
except ValueError as exc:
    raise InputValidationError(...) from exc
finally:
    release_resource()
```

Catch the narrowest relevant exception and preserve chaining.

### Q56. What is the difference between raising and re-raising?

**Answer:** `raise` creates or raises an exception. `raise` inside an active handler re-raises the original exception. `raise NewError(...) from exc` provides context and traceability.

### Q57. What are exceptions versus return values?

**Answer:** Exceptions represent unexpected or non-recoverable control flow. Invalid user input may be an expected validation result and should be represented with a structured response. Avoid exceptions for normal branching.

### Q58. How should custom exceptions be designed?

**Answer:** Create domain exceptions sparingly, with stable names and relevant fields. Map them to HTTP/API status codes at the boundary; do not expose internal exceptions to callers.

### Q59. What is logging versus print?

**Answer:** Logging supports levels, handlers, formats, filtering, and correlation IDs. Python apps should use `logging` or structured JSON logging rather than print.

### Q60. What should not be logged?

**Answer:** Secrets, credentials, raw sensitive prompts, private data, and full user text without policy. Log trace IDs, model versions, status codes, latency, token counts, and safe summaries.

---

## 6. OOP, Protocols, and Data Models

### Q61. What is a class in Python?

**Answer:** A class defines state and behavior. Instances store object state; methods operate on an instance. Python also allows dynamic attributes unless restricted.

### Q62. What is `__init__`?

**Answer:** `__init__` initializes a newly created object. `__new__` creates the instance and is rarely overridden.

### Q63. What is inheritance?

**Answer:** Inheritance allows a class to reuse and specialize a base class. Multiple inheritance can create MRO complexity. Favor composition unless an actual is-a relationship exists.

### Q64. What is polymorphism?

**Answer:** Objects with compatible behavior can be substituted through method calls. Python favors duck typing.

### Q65. What are instance, class, and static methods?

**Answer:** Instance methods receive `self`; class methods receive `cls`; static methods receive neither and are ordinary namespaced functions.

### Q66. What is encapsulation in Python?

**Answer:** Python uses naming conventions and properties rather than strict private fields. `_field` indicates internal use, while `__field` triggers name mangling.

### Q67. What is `@property`?

**Answer:** It exposes computed or validated attributes without ordinary attribute syntax:

```python
@property
def threshold(self):
    return self._threshold
```

### Q68. What are dunder methods?

**Answer:** Methods such as `__len__`, `__iter__`, `__call__`, and `__enter__` implement Python protocols. They enable natural iteration, context management, and container behavior.

### Q69. What is `@dataclass`?

**Answer:** A dataclass generates initialization and representation methods:

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class InferenceRequest:
    text: str
    model: str = "default"
```

Frozen dataclasses prevent field reassignment but nested objects may remain mutable.

### Q70. What is a protocol?

**Answer:** A structural protocol defines behavior without inheritance:

```python
from typing import Protocol

class Predictor(Protocol):
    def predict(self, text: str) -> float: ...
```

Static checkers can validate compatible classes.

### Q71. What is an abstract base class?

**Answer:** An ABC declares interfaces and may implement shared behavior. A protocol is structural and more Pythonic for dependency typing.

### Q72. What is composition?

**Answer:** Composition creates complex behavior by containing independent objects. It is often easier to test and replace than deep inheritance hierarchies.

### Q73. What is a singleton and why can it be risky?

**Answer:** A singleton guarantees one instance. It complicates testing, lifecycle, concurrency, and process isolation. A dependency container or application state object is often safer.

---

## 7. Typing and Testing

### Q74. What are type hints?

**Answer:** Hints describe expected types without changing runtime behavior:

```python
def rank(query: str, limit: int = 10) -> list[dict[str, object]]:
    ...
```

Tools such as mypy or pyright enforce them; Pydantic validates runtime data.

### Q75. What are `Optional`, `Union`, and `|`?

**Answer:** `Optional[str]` means `str | None`. `Union[int, float]` accepts either type. Modern Python generally uses `str | None` and `int | float`.

### Q76. What is `Any`?

**Answer:** `Any` disables type checking for a value. It is useful at migration boundaries but should not be the default for a public AI service contract.

### Q77. What is `TypedDict`?

**Answer:** TypedDict describes dictionary structure:

```python
from typing import TypedDict

class Result(TypedDict):
    label: str
    score: float
```

### Q78. What is `Literal`?

**Answer:** `Literal` restricts values:

```python
from typing import Literal

def route(mode: Literal["chat", "embed"]) -> str:
    ...
```

### Q79. What is Pytest?

**Answer:** Pytest discovers test functions and supports fixtures, parametrization, mocking, and async plugins.

```python
import pytest

@pytest.mark.parametrize("text", ["", "   "])
def test_rejects_blank_text(text):
    assert not text.strip()
```

### Q80. What is mocking?

**Answer:** Mocking replaces external dependencies in unit tests, such as model calls or databases. Assert behavior and inputs, not irrelevant implementation details.

### Q81. How do you test async code?

**Answer:** Use an async test framework/plugin and await async dependencies. Do not mix blocking calls inside an async test or endpoint.

### Q82. What is a fixture?

**Answer:** A fixture creates reusable test setup and cleanup. It may manage database sessions, temporary files, API clients, or fake model dependencies.

### Q83. What is test coverage?

**Answer:** Coverage measures which code lines or branches execute. It does not prove behavior or production quality. Prioritize critical branches and representative failure cases.

---

## 8. Concurrency and Async Python

### Q84. What is a thread?

**Answer:** Threads execute within one process and share memory. They help I/O tasks but do not provide parallel CPU execution in standard CPython for GIL-bound code.

### Q85. What is a process?

**Answer:** Processes have separate memory and Python runtimes. They can achieve CPU parallelism and isolate crashes. Interprocess communication and startup cost require care.

### Q86. What is the GIL?

**Answer:** CPython's Global Interpreter Lock allows only one thread to execute Python bytecode at a time. Native libraries, I/O, and separate processes can still parallelize.

### Q87. What is `async`/`await`?

**Answer:** Async functions run under an event loop and yield while waiting for I/O:

```python
import asyncio

async def main():
    response = await client.post("/infer", json={"text": "hello"})
```

It does not accelerate CPU-bound NumPy/Python work.

### Q88. What is a coroutine?

**Answer:** A coroutine is an async function call that can be awaited. Calling `async def` without awaiting does not execute it.

### Q89. What is a task?

**Answer:** `asyncio.create_task(coro)` schedules concurrent execution in the event loop:

```python
tasks = [asyncio.create_task(call_one(item)) for item in items]
results = await asyncio.gather(*tasks)
```

Use bounded concurrency for external services or GPUs.

### Q90. What is the difference between `asyncio.gather` and `TaskGroup`?

**Answer:** Both run tasks concurrently. `TaskGroup` provides structured concurrency and cancels/aggregates failure behavior more cleanly on supported Python versions.

### Q91. What is a semaphore?

**Answer:** A semaphore limits concurrent operations:

```python
gate = asyncio.Semaphore(10)
async with gate:
    return await call_model()
```

### Q92. What is blocking the event loop?

**Answer:** A CPU-heavy or synchronous I/O call stops other tasks from making progress. Use async-native libraries or move blocking work to a thread/process pool.

### Q93. How do you run blocking code safely?

**Answer:** `await asyncio.to_thread(function, *args)` is suitable for blocking I/O. `run_in_executor` is available for process/thread pools, but CPU-heavy ML preprocessing should use appropriate worker scaling.

### Q94. What is a queue?

**Answer:** Queues buffer work between producers and consumers. `asyncio.Queue` is for async tasks in one process; distributed brokers are required across processes or services.

### Q95. What is backpressure?

**Answer:** Backpressure prevents producers from overwhelming consumers. Implement bounded queues, semaphores, queue-depth limits, or rate limiting.

### Q96. What is a thread-safe data structure?

**Answer:** It is safe for concurrent access. Python containers' individual operations may be thread-safe under CPython but compound operations need explicit locks.

### Q97. How should shared model state be handled?

**Answer:** Load models once in application lifespan or process startup. Ensure the library is thread/process safe and avoid mutable per-request state. GPU models may need a dedicated worker pool.

---

## 9. Serialization and Binary Formats

### Q98. What is serialization?

**Answer:** Serialization converts objects to/from a representation for storage or transport. JSON is human-readable; pickle and joblib are Python-specific; protobuf and Arrow provide typed/efficient alternatives.

### Q99. Why avoid `pickle` from untrusted sources?

**Answer:** Pickle can execute arbitrary code during deserialization. Only load artifacts from trusted, integrity-protected sources and use safer formats for externally supplied data.

### Q100. What is JSON?

**Answer:** JSON supports strings, numbers, arrays, objects, booleans, and null. It cannot directly represent NumPy arrays or arbitrary Python objects, so convert explicitly.

### Q101. How do you serialize NumPy arrays?

**Answer:** Convert to lists for simple JSON APIs or use binary formats such as NumPy's NPY/NPZ, Arrow, or Protocol Buffers for ML artifacts and bulk transfer.

### Q102. What is Pydantic?

**Answer:** Pydantic validates and parses Python data classes at runtime. It is common with FastAPI for request/response schemas, nested models, and enum constraints.

### Q102. What should a Pydantic v1/v2 migration consider?

**Answer:** Know whether a codebase uses Pydantic v1 or v2. APIs such `.dict()`/`.json()` versus `.model_dump()`/`.model_dump_json()`, `Config` versus `model_config`, and validators differ. Check the framework's pinned versions.

---

## 10. NumPy and Pandas for AI

### Q103. What is vectorization?

**Answer:** Vectorization expresses operations over arrays so native code performs work instead of Python loops. It improves speed and readability for numerical workloads.

### Q104. What is broadcasting?

**Answer:** Arrays with compatible dimensions expand automatically. Dimensions are compared from the right and each must equal or be one.

### Q105. What is dtype?

**Answer:** A dtype defines element type and memory representation. Mixing or silently converting types can lose precision or cost memory.

### Q106. What is `np.nan` versus `None`?

**Answer:** `np.nan` is a numeric missing marker. `None` is a Python object. Pandas and NumPy conversions can mix representations; validate missingness before inference.

### Q107. What is Pandas indexing?

**Answer:** `.loc` uses labels and `.iloc` uses positions. Compound selection should use clear boolean masks.

### Q108. What is a Pandas view versus copy?

**Answer:** Views share underlying data; copies do not. Use `.copy()` where mutation of the source would be surprising. Pandas can emit `SettingWithCopyWarning`.

### Q109. How do you prevent a Pandas merge from multiplying rows?

**Answer:** Identify keys, validate uniqueness, check key coverage, and specify `validate="one_to_one"`, `"many_to_one"`, or `"many_to_many"` before merging.

### Q110. How do you handle data leakage in Pandas preprocessing?

**Answer:** Fit preprocessing only on training data and use pipelines or explicit train/test boundaries. Never compute target-derived statistics across the full dataset before splitting.

### Q111. What is chunked Pandas processing?

**Answer:** Pandas can read CSV or database data in chunks:

```python
for chunk in pd.read_csv("large.csv", chunksize=100_000):
    process(chunk)
```

It avoids loading the complete file at once.

### Q112. What is Polars and when might it replace Pandas?

**Answer:** Polars is a high-performance lazy/eager dataframe library optimized for modern hardware and parallel execution. It can help large analytic pipelines, while Pandas remains more established in ML ecosystems.

---

## 11. HTTP and API Fundamentals

### Q113. What are HTTP methods?

**Answer:** `GET` reads, `POST` creates or executes, `PUT` replaces, `PATCH` updates partially, and `DELETE` removes. AI inference is often `POST` because it performs computation and sends a body.

### Q114. What is an idempotent endpoint?

**Answer:** Repeated identical requests produce the same effect. `GET`, `PUT`, and `DELETE` are expected to be idempotent. Add an idempotency key to retried inference jobs or writes.

### Q115. What are common status codes?

**Answer:**

- 200 success
- 202 accepted for asynchronous work
- 400 malformed or invalid input
- 401 missing/invalid authentication
- 403 insufficient authorization
- 404 resource not found
- 409 conflict
- 413 payload too large
- 429 rate limited
- 422 validation failure
- 500 internal failure
- 503 unavailable

### Q116. What is a 422 error in FastAPI?

**Answer:** FastAPI/Pydantic returns 422 for request validation failures by default. It includes field location and validation messages. The format should be stable and not expose internals.

### Q117. What are headers used for in AI APIs?

**Answer:** Authentication, tenant identity, trace/correlation IDs, idempotency keys, content type, streaming negotiation, and provider-specific routing.

### Q118. What is CORS?

**Answer:** CORS controls browser access across origins. Set exact allowed origins for browser frontends and never use unrestricted credentials combinations casually.

### Q119. What is SSE?

**Answer:** Server-Sent Events stream server-to-client text over HTTP. It is useful for LLM token updates and progress. Use event names, reconnect identifiers, and heartbeats as appropriate.

### Q120. What is WebSocket streaming?

**Answer:** WebSockets provide bidirectional persistent connections. They fit interactive agents or voice, but require lifecycle, heartbeat, backpressure, and reconnection handling.

---

## 12. FastAPI for AI Services

### Q121. How does FastAPI differ from Flask for AI APIs?

**Answer:** FastAPI uses ASGI, native async support, Pydantic validation, dependency injection, and OpenAPI generation. Flask is synchronous-first in its core but supports async routes/plugins. FastAPI is a strong default for typed inference APIs.

### Q122. What is ASGI?

**Answer:** ASGI is the async Python web-server interface used by FastAPI. It supports request/response, WebSockets, lifespan events, and streaming.

### Q123. How do you define a basic endpoint?

**Answer:**

```python
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Prompt(BaseModel):
    text: str

@app.post("/infer")
def infer(body: Prompt):
    return {"result": model.predict(body.text)}
```

For I/O-bound calls, use `async def`; for CPU-bound work, use workers or thread/process pools.

### Q124. What is FastAPI dependency injection?

**Answer:** Dependencies are reusable functions/classes supplying configuration, database sessions, authentication, model clients, and rate limits:

```python
def get_predictor() -> Predictor:
    return app.state.predictor

@app.post("/infer")
def infer(body: Prompt, predictor=Depends(get_predictor)):
    ...
```

### Q125. How should models be loaded?

**Answer:** Load once during lifespan or application startup, store in app state, and expose a dependency for test replacement:

```python
@asynccontextmanager
async def lifespan(app):
    app.state.predictor = Predictor.load(...)
    yield
    await app.state.predictor.close()
```

Do not load a large model on every request.

### Q126. How do you validate input?

**Answer:** Use Pydantic fields, constraints, enums, nested models, custom validators, payload limits, and normalizers. Separate user-facing validation from model/registry errors.

```python
from pydantic import BaseModel, Field

class Prompt(BaseModel):
    text: str = Field(min_length=1, max_length=10000)
```

### Q127. How do you create custom errors?

**Answer:** Add an exception handler and return a stable schema:

```python
from fastapi import HTTPException

raise HTTPException(status_code=503, detail="model unavailable")
```

For multiple endpoints, use custom exceptions plus centralized handlers.

### Q128. How do you stream an LLM response in FastAPI?

**Answer:** Use `StreamingResponse` with an async generator:

```python
from fastapi.responses import StreamingResponse

@app.post("/chat")
async def chat(body: Prompt):
    async def tokens():
        async for token in model.stream(body.text):
            yield f"data: {json.dumps({'delta': token})}\n\n"
    return StreamingResponse(tokens(), media_type="text/event-stream")
```

Handle disconnects, partial output, buffering, timeout, and client cancellation.

### Q129. What is `StreamingResponse`?

**Answer:** It sends content progressively instead of constructing the complete response in memory. It is useful for text generation but can weaken certain response-level middleware and retries.

### Q130. How do you implement SSE formatting safely?

**Answer:** JSON-encode event data, separate event names from payload, emit heartbeats for proxy stability, and remove or redact unsafe content. Ensure each event is small and newline-safe.

### Q131. How do you prevent blocking the FastAPI event loop?

**Answer:** Use async HTTP/database clients and run blocking Python calls in `asyncio.to_thread`. For GPU-heavy or subprocess work, use a separate worker pool/process and bounded queues.

### Q132. How do you configure request timeouts?

**Answer:** Set model/provider, server, and upstream timeouts independently. Return a 504 or fallback state, cancel downstream work, and avoid retrying irreversible actions.

### Q133. How do you implement retries in FastAPI?

**Answer:** Retry only transient failures, use exponential backoff and jitter, cap attempts, preserve idempotency, and propagate an explicit retry state. Model calls often use per-provider retry budgets.

### Q134. How do you implement background jobs?

**Answer:** Use `202 Accepted` and a durable job queue for long work. FastAPI `BackgroundTasks` is suitable for short cleanup but is not a distributed queue or crash recovery mechanism.

### Q135. How do you configure CORS?

**Answer:**

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://app.example.com"],
    allow_methods=["POST", "GET"],
    allow_headers=["Authorization", "Content-Type", "X-Trace-ID"],
)
```

Keep origins and credentials policy narrow.

### Q136. How do you implement authentication and authorization?

**Answer:** Authentication verifies identity. Authorization verifies action and data scope. Use bearer/OIDC/API-key middleware or dependencies, validate tenant and resource scope, and reject access before retrieval or tool execution.

### Q137. How do you integrate API keys for model providers?

**Answer:** Store provider keys in a secret manager or environment variable, mount them with least privilege, and never return/log them. Rotate keys and support separate dev/prod identities.

### Q138. What is middleware in FastAPI?

**Answer:** Middleware wraps every request/response for tracing, metrics, auth, compression, timeout, or tenant context. Avoid doing expensive synchronous work in middleware.

### Q139. How do you propagate correlation IDs?

**Answer:** Accept or generate a trace ID, add it to request state/logging context, and propagate it to retrieval, model providers, tools, and response headers.

### Q140. How do you expose health checks?

**Answer:** Separate liveness and readiness. Liveness confirms the process is alive; readiness confirms dependencies and models are loaded and usable.

### Q141. How do you generate OpenAPI schemas?

**Answer:** Pydantic fields and FastAPI decorators generate OpenAPI. Configure tags, summaries, response models, and security schemes. Remove internal/unavailable routes in production where appropriate.

### Q142. How do you disable or protect API docs?

**Answer:** Configure `docs_url=None`, `redoc_url=None`, and `openapi_url=None` for sensitive public services or protect them behind authentication. Internal environments may expose docs with access control.

### Q143. How do you define response models?

**Answer:** `response_model=` constrains and filters the response. This prevents accidental secret/internal field leakage and provides typed API documentation.

### Q144. How do you handle large file uploads?

**Answer:** Enforce size limits, stream uploads, validate extension and content, scan files, store quarantined content, and parse asynchronously. Do not load the full document into memory unless needed.

### Q145. How do you implement rate limiting?

**Answer:** Limit by tenant, API key, user, and IP with a distributed store. Include burst rules and `Retry-After` headers. Do not rely solely on application-instance in-memory counters.

### Q146. How do you ensure idempotency for inference jobs?

**Answer:** Accept an idempotency key, store status/result by tenant and key, validate key reuse with the same request, and return a stable response. Transactionally update job state.

### Q147. How do you run FastAPI in production?

**Answer:** Use a production ASGI server such as Uvicorn/Gunicorn, set worker count based on CPU/GPU and memory, use graceful shutdown, reverse proxy/TLS, readiness probes, and centralized logs.

### Q148. How many FastAPI workers should use a GPU model?

**Answer:** There is no universal number. Account for VRAM, concurrent sequence memory, batch size, and model library thread behavior. Often one model-serving process per GPU or bounded model replicas are safer than many independent copies.

### Q149. How do you test FastAPI endpoints?

**Answer:** Use `TestClient` or async HTTP transport and replace model/provider dependencies. Test validation, auth, streaming, exceptions, and shutdown/lifespan separately.

### Q150. How do you implement graceful shutdown?

**Answer:** Stop accepting new work, drain active requests/jobs, close clients, release model/GPU resources, flush telemetry, and enforce a maximum drain period.

---

## 13. Flask for AI Services

### Q151. When is Flask suitable for an AI service?

**Answer:** Flask is suitable for smaller typed services, existing Flask applications, synchronous model inference, batch endpoints, webhooks, and low operational complexity.

### Q152. How do you define a Flask AI endpoint?

**Answer:**

```python
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.post("/infer")
def infer():
    data = request.get_json(silent=True) or {}
    return jsonify(result=predict(data["text"]))
```

Validate keys and types explicitly.

### Q153. How do you load a model once in Flask?

**Answer:** Initialize models before request handling in an app factory, extension, or `before_serving` lifecycle mechanism. Store it in `app.extensions` or app state and close resources on shutdown.

### Q154. How does Flask handle synchronous and async routes?

**Answer:** Flask 2 supports async views through async support, but sync functions and blocking libraries require a worker strategy. Review Flask and dependency versions before choosing async behavior.

### Q155. How do you stream responses in Flask?

**Answer:**

```python
@app.get("/stream")
def stream():
    def generate():
        for token in model.stream("hello"):
            yield f"data: {json.dumps({'delta': token})}\n\n"
    return Response(generate(), mimetype="text/event-stream")
```

Set proxy buffering appropriately and handle client disconnects.

### Q156. How do you run Flask production server?

**Answer:** Use Gunicorn or another WSGI server, not Flask's development server. Configure workers/processes, timeouts, TLS/reverse proxy, and graceful shutdown.

### Q157. How do you create an app factory in Flask?

**Answer:** An app factory returns a configured app:

```python
def create_app(config=None):
    app = Flask(__name__)
    app.config.update(config or {})
    register_routes(app)
    return app
```

It improves testability and supports multiple environments.

### Q158. How do you test Flask endpoints?

**Answer:** Use the Flask test client or an ASGI/HTTP client bridge, inject fake model dependencies, and test status, JSON schema, validation, auth, and error handling.

### Q159. How do you add request context to logs in Flask?

**Answer:** Use `g` or middleware to store trace/user/tenant identifiers, and attach them to structured log records. Never log raw secret headers or sensitive payloads.

### Q160. How do you use Flask Blueprints for AI services?

**Answer:** Blueprints group routes such as `/chat`, `/embed`, `/batch`, and `/health`. Keep model dependencies in application/extension state and avoid global mutable route state.

---

## 14. Serving Libraries and GPU Workloads

### Q161. What is uvicorn and gunicorn?

**Answer:** Uvicorn is an ASGI server. Gunicorn is a process manager supporting WSGI workers and, with Uvicorn workers, ASGI applications. Gunicorn handles process lifecycle; Uvicorn handles async request execution.

### Q162. How do you calculate worker count?

**Answer:** Consider CPU cores, async I/O, memory, model replicas, GPU VRAM, and concurrency. Load-test P95/P99 latency and throughput. For CPU-bound sync endpoints, more workers often help until memory/contention limits dominate.

### Q163. What is multiprocessing pickle?

**Answer:** Multiprocessing may serialize objects across processes. Large ML models should be inherited or loaded per worker rather than serialized for every call. Startup and memory overhead matter.

### Q164. How do you implement a bounded thread pool for model inference?

**Answer:**

```python
from concurrent.futures import ThreadPoolExecutor
import asyncio

executor = ThreadPoolExecutor(max_workers=4)
loop = asyncio.get_running_loop()
result = await loop.run_in_executor(executor, model.predict, text)
```

Prefer dependency-owned executors and explicit shutdown.

### Q165. What is batching for AI inference?

**Answer:** Dynamic batching groups requests within a small delay to improve GPU utilization. It adds bounded latency and requires tensor padding, timeout, max-batch, and result association logic.

### Q166. What is a warm-up request?

**Answer:** A warm-up runs representative inference after model load to initialize kernels, caches, and compilation. It reduces cold-start latency but must not hide memory or shape issues.

### Q167. What is cold start?

**Answer:** Cold start includes process/model startup, library initialization, and first-run compilation. Use warm instances, readiness gates, smaller models, caching, or lazy loading carefully.

### Q168. How do you handle CUDA out-of-memory errors?

**Answer:** Reduce batch/sequence size, release unused state, set limits, route by workload, use quantization/offload, and isolate replicas. Return a structured overload state rather than silently retrying.

### Q169. How do you choose sync or async model calls?

**Answer:** Use async for I/O and streaming-capable providers. Use sync/worker execution for CPU/GPU libraries that block. Do not expose an async endpoint that calls a long synchronous dependency without offloading.

### Q170. What is ONNX Runtime integration?

**Answer:** ONNX Runtime executes standardized exported models on CPU/GPU providers. It can reduce framework overhead and improve portability. Validate numerical and preprocessing parity against the source model.

### Q171. What is a model client abstraction?

**Answer:** A client interface isolates providers and transports:

```python
class EmbeddingClient(Protocol):
    async def embed(self, text: str) -> list[float]: ...
```

It enables fallback, mocks, retries, and provider replacement.

---

## 15. AI Endpoint Patterns

### Q172. How should an inference endpoint be designed?

**Answer:** Include request ID, tenant context, model/prompt version, validated input, timeout, structured output, fallback, metrics, and audit-safe logging. Version the API independently from the model.

### Q173. How do you support A/B model routing?

**Answer:** Hash a stable tenant/user ID or sample randomly, enforce experiment eligibility, return variant metadata, and route logs to the same experiment system. Keep deterministic behavior for a given user.

### Q174. How do you implement model fallback?

**Answer:** Fallback on provider failure or policy-defined quality/timeout conditions. Prefer another model/provider or rules. Confirm privacy and authorization; do not silently change task semantics.

### Q175. How do you implement circuit breaking?

**Answer:** Track failures and open the circuit after a threshold. Reject or fallback without hitting the dependency during cooldown, then probe recovery. Reset counters and fallback state safely.

### Q176. How do you implement rate limiting for expensive inference?

**Answer:** Limit before entering queues or model execution. Use tenant token budgets, concurrency limits, and request cost estimates. Return structured retry information.

### Q177. How do you implement queue-backed inference?

**Answer:** Validate and persist a job, publish it to a broker, return 202 plus job ID, and support status/result endpoints. Workers update lease, attempt, output, and expiry fields safely.

### Q178. How do you handle cancellation?

**Answer:** Stop downstream generation when client disconnect or timeout occurs. For provider SDKs, propagate cancellation/abort; for jobs, mark cancellation and prevent side effects.

### Q179. How do you make tool calls safe?

**Answer:** Validate JSON arguments, use strict schemas, authorize tool and tenant, run read-only tools by default, require approval for side effects, and enforce timeouts and audit logs.

### Q180. How do you implement RAG endpoint boundaries?

**Answer:** Receive a query and options, enforce retrieval tenant filters/ACL, retrieve, rerank, construct bounded context, call the model, verify claims/citations, and return sources separately from generated text.

### Q181. How do you implement embeddings endpoints?

**Answer:** Normalize input, enforce total token limits/batch size, validate dimensions, use provider batching, and return vectors with model/version metadata. Avoid mixing embedding models in the same index.

### Q182. How do you implement moderation?

**Answer:** Moderate both input and output, with policy-specific tiers and human escalation. Use the moderation result before retrieval/tool calls and preserve privacy. Do not rely on a single classifier.

### Q183. How do you implement output schema enforcement?

**Answer:** Use Pydantic structured models and provider structured-output tools when available. For unsupported providers, use constrained prompts plus parsing and validation; retry only safely.

### Q184. How do you implement JSON parsing for model output?

**Answer:**

```python
import json
from pydantic import ValidationError

try:
    payload = json.loads(raw)
    result = Result.model_validate(payload)
except (json.JSONDecodeError, ValidationError):
    raise OutputValidationError("invalid model output")
```

Do not execute model-produced code or blindly evaluate JSON.

### Q185. How do you isolate tenant data?

**Answer:** Place tenant ID in every request/state/store key, enforce it at retrieval, cache, tool, database, and logs, and test cross-tenant negative cases. Never trust prompt-only tenancy.

### Q186. How do you implement caching for AI responses?

**Answer:** Cache exact, normalized, tenant-safe requests or stable prefix results. Include model, prompt, retrieval index, tenant policy, and options in the cache key. Set TTL and bypass for sensitive requests.

### Q187. How do you prevent cache poisoning in RAG?

**Answer:** Store only authorized, validated, versioned content. Include document tenant/ACL and index version in keys. Prevent users from overwriting trusted cache entries.

### Q188. How do you implement graceful degradation?

**Answer:** Expose ordered fallbacks: cache, narrower retrieval, smaller model, rules, or human escalation. Attach quality/degraded status and never represent fallback as full service.

---

## 16. Observability and Security

### Q189. What metrics should an AI service expose?

**Answer:** Request count, status, latency P50/P95/P99, queue depth, error/retry/circuit state, token usage, model/provider, cache hit rate, GPU utilization, batch size, and quality/guardrail samples.

### Q190. What is a trace in AI systems?

**Answer:** A trace links retrieval, prompt construction, model calls, tools, retries, and final response under one correlation ID. It must redact sensitive fields and support sampling.

### Q191. How do you monitor streaming latency?

**Answer:** Measure time to first token, inter-token latency, complete latency, cancellation rate, incomplete streams, bytes/tokens emitted, and provider-specific error stages.

### Q192. How do you monitor model quality in production?

**Answer:** Use online guardrails, feedback, human review, sampled offline evaluation, claim/citation checks, slice metrics, and user outcomes. Avoid relying only on automated LLM-as-a-judge.

### Q193. How do you protect secrets?

**Answer:** Use environment injection or a secret manager, least privilege, short-lived credentials, auditing, and secret scanning. Never place provider keys in source, logs, URLs, or prompts.

### Q194. How do you defend against prompt injection?

**Answer:** Treat retrieved/user content as untrusted data. Separate instructions, apply ACL before retrieval, constrain output/tools, validate tool arguments, limit privileges, and verify sensitive claims/actions.

### Q195. How do you defend against SSRF through model tools?

**Answer:** Allowlist schemes and destinations, block metadata/private ranges, disable redirects or revalidate them, enforce DNS/IP checks, and run tools with least network privilege.

### Q196. How do you prevent excessive cost?

**Answer:** Apply token/context budgets, concurrency limits, caching, model routing, output limits, per-tenant quotas, provider budgets, autoscaling rules, and cost alerts.

### Q197. How do you implement audit logs?

**Answer:** Record actor, tenant, model/prompt/tool versions, authorization decision, request intent, action and outcome, timestamps, and trace ID. Store immutable copies with access control and retention.

### Q198. How do you redact prompt logs?

**Answer:** Redact PII/secrets before logging, hash identifiers if needed, keep raw content only in approved storage, and permit policy-based sampling. Validate redaction with tests.

---

## 17. Testing and Deployment

### Q199. What belongs in unit tests for ML services?

**Answer:** Input validation, output parsing, retry logic, auth, fallback, tool authorization, cache behavior, and model-client adapters using fake implementations.

### Q200. What belongs in integration tests?

**Answer:** Real service startup/lifespan, database/queue/provider emulation, serialization, streaming, authorization, retrieval filters, and shutdown behavior.

### Q201. How do you test a streaming endpoint?

**Answer:** Assert status and media type, consume chunks incrementally, verify event format, cancellation, malformed provider stream, timeout, partial output, and no secrets.

### Q202. What is contract testing?

**Answer:** Contract tests validate the expected request/response behavior of provider integrations. It catches provider API and schema drift independently of full end-to-end tests.

### Q203. How do you test prompt changes?

**Answer:** Version prompts, maintain a representative regression dataset, evaluate task slices and refusal behavior, compare old/new outputs, and deploy through canary.

### Q204. How do you test model upgrades?

**Answer:** Run offline parity/regression suites, shadow traffic, output schema tests, latency/cost benchmarks, guardrail/safety suites, and canary rollout.

### Q205. What belongs in Docker for a Python AI service?

**Answer:** Locked dependencies, non-root user, minimal base image, model artifact handling, environment configuration, health command, timeouts, and graceful signal support.

### Q206. What is preloading versus lazy loading?

**Answer:** Preloading improves readiness but increases startup and memory. Lazy loading can handle rare models with smaller startup but creates cold-start latency and concurrency races.

### Q207. What is a canary release for an AI endpoint?

**Answer:** Route a small tenant/user slice to a new model/provider/prompt, compare quality, latency, cost, and guardrails, then expand or rollback.

### Q208. What is rollback in an AI service?

**Answer:** Rollback restores a known prompt, model, retrieval index, and API behavior. It should be versioned, tested, observable, and fast even if model artifacts are large.

### Q209. What is immutable deployment?

**Answer:** Each deployment uses immutable image/artifact IDs and configuration. It avoids modifying live servers and makes incident tracing and rollback reliable.

### Q210. What is a feature flag for AI behavior?

**Answer:** A flag enables routing, fallback, streaming, or prompt/model variants without redeploying. Include tenant, percentage, kill switch, expiry, audit, and default-off policies.

---

## 18. Senior-Level Interview Scenarios

### Q211. Design a FastAPI chat service.

**Answer:** Clarify throughput, context, auth, latency, streaming, providers, and retention. Use Pydantic schemas, lifespan model loading, RAG dependencies, provider abstraction, streaming, cancellation, tenant isolation, and async telemetry.

Add queue limits, rate limits, cache/prefix reuse, circuit breakers, audit redaction, prompt/version metadata, health/readiness, and canary rollout.

### Q212. Design a batch document classification API.

**Answer:** Accept a durable job or object IDs instead of sending huge bodies. Validate file type/size, quarantine and parse asynchronously, preserve idempotency, process bounded batches, and expose status/results.

For cloud scale, use a queue and worker autoscaling; for in-process scale, use bounded executors and batch inference.

### Q213. Design an embeddings service.

**Answer:** Normalize text and tokenize within limits, batch by token budget, use retries and timeout, return dimension/model metadata, and expose a deterministic idempotent API.

Version the embedding model and index together. Cache by tenant-safe content/model key and monitor drift and dimension mismatches.

### Q214. Design an enterprise RAG API.

**Answer:** Authenticate, retrieve only ACL-authorized chunks, run hybrid retrieval/reranking, construct bounded context, call a grounded model, validate/cite claims, and enforce tool output restrictions.

Separate retrieval and generation metrics; expose document lineage; support index/document freshness and tenant isolation.

### Q215. What happens when provider latency spikes?

**Answer:** Time out the provider, cancel downstream work, open/budget the circuit, use cached/fallback model/rules, shed load, and emit alerts. Preserve user-facing status and avoid repeated retries.

### Q216. How do you scale 100 concurrent LLM requests?

**Answer:** Measure memory/sequence cost first. Add bounded queues, continuous/dynamic batching, provider concurrency limits, caching, model replicas, streaming, autoscaling, and per-tenant limits.

GPU replica count is constrained by VRAM and KV-cache tail; CPU proxy workers may be independent of model workers.

### Q217. How do you prevent memory growth in an LLM API?

**Answer:** Bound request bodies/context, stream rather than buffer output, release provider/KV state, limit concurrent sequences, use bounded queues/caches, monitor per-process memory, and restart/rotate only as a controlled safeguard.

### Q218. How do you handle Python dependency drift?

**Answer:** Lock direct/transitive dependencies, build immutable containers, pin ML/Pydantic/framework versions, test upgrades, scan vulnerabilities, and use a versioned artifact registry.

### Q219. How do you choose FastAPI versus Flask for a team?

**Answer:** Choose FastAPI for typed APIs, async I/O, OpenAPI, streaming, and dependency injection. Choose Flask for existing synchronous applications and simple operator familiarity. The more important decision is lifecycle, serving, observability, and deployment consistency.

### Q220. How do you migrate a Flask model endpoint to FastAPI?

**Answer:** Define a shared predictor client and schemas, add endpoint contract tests, run both in shadow/canary, migrate auth/tracing/health, preserve status/error semantics, and decommission only after stable rollback and metrics.

---

## 19. Rapid Review

- **Mutable default arguments:** avoid.
- **`is` vs `==`:** identity vs value.
- **List vs tuple:** mutable vs immutable.
- **Iterator vs iterable:** consumed vs capable of returning iterator.
- **Generator:** lazy and memory-efficient.
- **Context manager:** guarantees cleanup.
- **Decorator:** wraps behavior; preserve metadata.
- **Exception:** catch narrow errors and chain causes.
- **Dataclass:** clear typed state.
- **Protocol:** structural interface.
- **GIL:** serializes CPython bytecode, not I/O/native libraries.
- **Async:** for I/O/streaming, not CPU-heavy Python.
- **Semaphore:** bounded concurrency.
- **Pydantic:** runtime request validation.
- **FastAPI:** ASGI, async, dependency injection, OpenAPI.
- **Flask:** simple WSGI/sync-first ecosystem.
- **Lifespan:** load and close shared model resources once.
- **Streaming:** use async generator and cancellation handling.
- **BackgroundTasks:** short in-process work only.
- **Queue:** durable distributed jobs.
- **Circuit breaker:** stop repeated calls to unhealthy dependencies.
- **Idempotency:** safe retry and duplicate control.
- **Correlation ID:** trace one request across systems.
- **Health:** liveness versus readiness.
- **Secrets:** never prompt, URL, source, or log.
- **Cache key:** include model, prompt, tenant, options, index version.
- **A/B:** stable routing and outcome attribution.
- **Fallback:** explicit degraded quality.
- **GPU:** model replicas and VRAM dominate worker design.
- **Production:** load-test P95/P99, cost, memory, cancellation, and rollback.