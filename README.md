# debounce-kit

Debounce and throttle helpers with leading and trailing options.

```python
from debounce_kit import Debouncer, Throttler

calls = []

def record(x):
    calls.append(x)

# Trailing debounce: only the last call in a burst runs.
d = Debouncer(0.5, record)
d(1)
d(2)
d.flush()  # calls == [2]

# Leading throttle: first call runs immediately, then at most once per interval.
t = Throttler(1.0, record)
t(3)      # calls == [2, 3]
t(4)      # ignored
t.flush() # no trailing call by default
```

## Why this exists

Most debounce and throttle implementations are written for a single runtime and
hard-code `setTimeout` or `time.monotonic`. That makes them awkward to test and
impossible to reuse across a CLI, a web handler, and a worker. This library
separates the timing decision from the timer itself: you pass a `clock` callable
and the library never sleeps. The trade-off is that you must call `flush()`
when you want a pending trailing call to run immediately, but in return the
behaviour is deterministic and testable without a real clock.

## The awkward edge

A debouncer with `leading=True` and `trailing=True` will invoke the function
twice for a burst that lasts longer than `wait`: once at the start and once at
the end. That is the standard behaviour, but it surprises people who expect a
single call. If you want exactly one call per burst, pick one side.

## API

### `Debouncer(wait, func, *, leading=False, trailing=True, clock=None)`

Calls `func(*args, **kwargs)` after `wait` seconds of silence. If `leading` is
`True`, the first call in a burst runs immediately. If `trailing` is `True`,
the last call in a burst runs after the wait. At least one of `leading` or
`trailing` must be `True`.

- `flush()`: immediately run the pending trailing call, if any.

### `Throttler(interval, func, *, leading=True, trailing=False, clock=None)`

Calls `func(*args, **kwargs)` at most once per `interval` seconds. If `leading`
is `True`, the first call runs immediately. If `trailing` is `True`, the last
call in a burst runs when the interval ends. At least one of `leading` or
`trailing` must be `True`.

- `flush()`: immediately run the pending trailing call, if any.

Both classes accept a `clock` callable returning a float. The default is
`time.monotonic`.
