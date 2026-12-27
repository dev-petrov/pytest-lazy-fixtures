from __future__ import annotations

from inspect import Parameter, isfunction
from typing import TYPE_CHECKING, Callable

from ._compat import signature
from .lazy_fixture import LazyFixtureWrapper

if TYPE_CHECKING:
    import pytest


def _fill_unbound_params(
    func: Callable[..., object], args: tuple[object, ...], kwargs: dict[str, object]
) -> tuple[tuple[object, ...], dict[str, object]]:
    """Fill required parameters with lazy fixtures, respecting positional-only arguments."""
    try:
        sig = signature(func)
    except (ValueError, TypeError):
        # Cowardly refuse to figure out the missing params
        return args, kwargs

    bound = sig.bind_partial(*args, **kwargs)

    # Apply the defaults arguments, as we don't want to override them.
    bound.apply_defaults()

    positional = []
    for name, param in sig.parameters.items():
        if name in bound.arguments:
            continue
        if param.kind is Parameter.POSITIONAL_ONLY:
            positional.append(LazyFixtureWrapper(name))
        else:
            kwargs[name] = LazyFixtureWrapper(name)

    return (*args, *positional), kwargs


class LazyFixtureCallableWrapper(LazyFixtureWrapper):
    _func: Callable | None
    args: tuple
    kwargs: dict

    def __init__(self, callable_or_name: Callable | str, *args, **kwargs):
        self.args = args
        self.kwargs = kwargs

        if callable(callable_or_name):
            self._func = callable_or_name
            self.name = (
                callable_or_name.__name__ if isfunction(callable_or_name) else callable_or_name.__class__.__name__
            )
            self.args, self.kwargs = _fill_unbound_params(self._func, args, kwargs)
        else:
            self.name = callable_or_name
            self._func = None

    def get_func(self, request: pytest.FixtureRequest) -> Callable:
        func = self._func
        if func is None:
            func = self.load_fixture(request)
            if not callable(func):
                msg = "Passed fixture is not callable"
                raise TypeError(msg)
        return func


def lfc(name: Callable | str, *args, **kwargs) -> LazyFixtureCallableWrapper:
    """lfc is a lazy fixture callable."""
    return LazyFixtureCallableWrapper(name, *args, **kwargs)
