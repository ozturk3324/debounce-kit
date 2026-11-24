import time
from typing import Callable, Optional, Any


class Debouncer:
    """Debounce calls: only invoke after ``wait`` seconds of silence.

    ``leading`` controls whether the first call in a burst is invoked immediately.
    ``trailing`` controls whether the last call after the wait is invoked.

    The clock is injectable so tests never depend on wall-clock time.
    """

    def __init__(
        self,
        wait: float,
        func: Callable[..., Any],
        *,
        leading: bool = False,
        trailing: bool = True,
        clock: Optional[Callable[[], float]] = None,
    ) -> None:
        if not callable(func):
            raise TypeError("func must be callable")
        if wait < 0:
            raise ValueError("wait must be non-negative")
        if not leading and not trailing:
            raise ValueError("at least one of leading or trailing must be True")
        self.wait = float(wait)
        self.func = func
        self.leading = leading
        self.trailing = trailing
        self._clock = clock or time.monotonic
        self._last_call_time: Optional[float] = None
        self._timer: Optional[float] = None
        self._last_args: Optional[tuple] = None
        self._last_kwargs: Optional[dict] = None
        self._pending = False

    def __call__(self, *args: Any, **kwargs: Any) -> None:
        now = self._clock()
        if self._timer is None or now - self._timer >= self.wait:
            # Start of a new burst.
            if self.leading:
                self._invoke(args, kwargs)
            self._timer = now
            self._pending = self.trailing
        else:
            # Within the wait window; extend the timer.
            self._timer = now
            self._pending = self.trailing
        self._last_args = args
        self._last_kwargs = kwargs

    def flush(self) -> None:
        """Immediately invoke the pending trailing call, if any."""
        if self._pending:
            self._pending = False
            self._invoke(self._last_args, self._last_kwargs)

    def _invoke(self, args: tuple, kwargs: dict) -> None:
        if args is None:
            args = ()
        if kwargs is None:
            kwargs = {}
        self.func(*args, **kwargs)


class Throttler:
    """Throttle calls: invoke at most once per ``interval`` seconds.

    ``leading`` controls whether the first call in a burst is invoked immediately.
    ``trailing`` controls whether the final call after the interval is invoked.

    The clock is injectable so tests never depend on wall-clock time.
    """

    def __init__(
        self,
        interval: float,
        func: Callable[..., Any],
        *,
        leading: bool = True,
        trailing: bool = False,
        clock: Optional[Callable[[], float]] = None,
    ) -> None:
        if not callable(func):
            raise TypeError("func must be callable")
        if interval < 0:
            raise ValueError("interval must be non-negative")
        if not leading and not trailing:
            raise ValueError("at least one of leading or trailing must be True")
        self.interval = float(interval)
        self.func = func
        self.leading = leading
        self.trailing = trailing
        self._clock = clock or time.monotonic
        self._last_invoke_time: Optional[float] = None
        self._last_args: Optional[tuple] = None
        self._last_kwargs: Optional[dict] = None
        self._pending = False

    def __call__(self, *args: Any, **kwargs: Any) -> None:
        now = self._clock()
        if self._last_invoke_time is None or now - self._last_invoke_time >= self.interval:
            if self.leading:
                self._invoke(args, kwargs)
                self._last_invoke_time = now
                self._pending = False
            else:
                # No leading call; schedule a trailing call at the end of the interval.
                self._last_invoke_time = now
                self._pending = self.trailing
        else:
            # Within the interval; remember the latest arguments for a trailing call.
            self._pending = self.trailing
        self._last_args = args
        self._last_kwargs = kwargs

    def flush(self) -> None:
        """Immediately invoke the pending trailing call, if any."""
        if self._pending:
            self._pending = False
            self._invoke(self._last_args, self._last_kwargs)

    def _invoke(self, args: tuple, kwargs: dict) -> None:
        if args is None:
            args = ()
        if kwargs is None:
            kwargs = {}
        self.func(*args, **kwargs)
