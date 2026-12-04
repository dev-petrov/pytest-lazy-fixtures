from __future__ import annotations

from operator import attrgetter

import pytest
from pytest_fixture_classes import fixture_class

from pytest_lazy_fixtures import lf, lfc
from pytest_lazy_fixtures.lazy_fixture import LazyFixtureWrapper
from pytest_lazy_fixtures.lazy_fixture_callable import LazyFixtureCallableWrapper
from tests.entity import DataNamedTuple, Entity


def test_lazy_fixture_repr():
    assert str(LazyFixtureWrapper("fixture")) == "fixture"


def test_lazy_fixture_callable_repr():
    assert str(LazyFixtureCallableWrapper("fixture")) == "fixture"


@pytest.mark.parametrize(
    ("first", "second", "other"),
    [
        (
            lf("one"),
            lf("two"),
            4,
        ),
    ],
)
def test_lazy_fixture(first, second, other):
    assert first == 1
    assert second == 2
    assert other == 4


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        (
            {"a": [lf("one"), lf("two")]},
            {"a": [1, 2]},
        ),
        (
            {"a": {lf("one"), lf("two")}},
            {"a": {1, 2}},
        ),
        (
            {
                lf("three"),
                lf("two"),
                lf("three"),
            },
            {3, 2},
        ),
        ([lf("three"), lf("two")], [3, 2]),
        (
            {
                "first_level": {
                    "second_level": (
                        lf("one"),
                        lf("one"),
                        lf("two"),
                    ),
                    "not_lazy_fixture": 1,
                },
            },
            {"first_level": {"second_level": (1, 1, 2), "not_lazy_fixture": 1}},
        ),
    ],
)
def test_lazy_fixture_data_types(actual, expected):
    assert actual == expected


@pytest.mark.parametrize("item", [lf("four")])
def test_lazy_fixture_with_fixtures(item):
    assert item == 4


@pytest.mark.parametrize(
    ("only_entity", "entity_value"),
    [
        (
            lf("entity"),
            lf("entity.value"),
        ),
    ],
)
def test_lazy_fixture_with_attrs(only_entity, entity_value):
    assert isinstance(only_entity, Entity)
    assert entity_value == 1


@pytest.mark.parametrize(
    "message",
    [
        lfc(
            "There is two lazy fixture args, {} and {}! And one kwarg {field}! And also simple value {simple}".format,
            lf("one"),
            lf("two"),
            field=lf("three"),
            simple="value",
        ),
    ],
)
def test_lazy_fixture_callable_with_func(message):
    assert message == "There is two lazy fixture args, 1 and 2! And one kwarg 3! And also simple value value"


@pytest.mark.parametrize(
    "value",
    [
        lfc(
            attrgetter("value"),
            lf("entity"),
        ),
    ],
)
def test_lazy_fixture_callable_with_class(value, entity):
    assert value == entity.value


@pytest.mark.parametrize(
    "formatted",
    [
        lfc(
            "entity_format",
            lf("entity"),
        ),
    ],
)
def test_lazy_fixture_callable_with_lf(formatted, entity):
    assert formatted == {"value": entity.value}


@pytest.mark.parametrize(
    "result",
    [
        lfc(
            "entity.sum",
            lf("two"),
        ),
    ],
)
def test_lazy_fixture_callable_with_attr_lf(result):
    assert result == 3


@pytest.mark.parametrize("foo", [lfc(lambda one=42: str(one), lf("one"))])
def test_lazy_fixture_callable_defaults_are_ignored(foo):
    assert foo == "1"


@pytest.mark.parametrize("data", [DataNamedTuple(a=1, b=2)])
def test(data):
    assert data.a == 1
    assert data.b == 2


def test_foo(fixture2):
    pass


@pytest.mark.parametrize(
    "test_dict",
    [
        {lf("fixture_a"): lf("fixture_b")},
    ],
)
def test_dict_a_b(test_dict):
    assert test_dict == {"a": "b"}


@pytest.mark.parametrize(
    "filters",
    [
        {
            "users": [
                lfc(lambda v: v.upper(), lf("username")),
                lfc(lambda v: v.lower(), lf("username")),
            ]
        },
    ],
)
def test_indirect_fixture(filters):
    assert filters == {"users": ["ALESSIO", "alessio"]}


def test_fixture_not_callable(request):
    fixture = lfc("entity")

    with pytest.raises(TypeError, match="Passed fixture is not callable"):
        fixture.get_func(request)


@pytest.fixture
def value_for_is_test(request):
    return request.param


expected_dict = {"a": "b"}


@pytest.mark.parametrize("value_for_is_test", [expected_dict], indirect=True)
def test_is_dict(value_for_is_test):
    assert value_for_is_test is expected_dict


expected_list = [1, 2, 3]


@pytest.mark.parametrize("value_for_is_test", [expected_list], indirect=True)
def test_is_list(value_for_is_test):
    assert value_for_is_test is expected_list


expected_tuple = (1, 2, 3)


@pytest.mark.parametrize("value_for_is_test", [expected_tuple], indirect=True)
def test_is_tuple(value_for_is_test):
    assert value_for_is_test is expected_tuple


expected_set = {1, 2, 3}


@pytest.mark.parametrize("value_for_is_test", [expected_set], indirect=True)
def test_is_set(value_for_is_test):
    assert value_for_is_test is expected_set


repeated_lazy_container = [lf("one")]
nested_lazy_container = [
    [lf("one"), expected_dict],
    [lf("two"), expected_list],
    [lf("one"), expected_tuple],
    {"nested": [lf("one"), expected_dict, lf("two")]},
    {lf("one"): expected_dict},
    expected_dict,
    repeated_lazy_container,
    repeated_lazy_container,
]


@pytest.mark.parametrize("value", [nested_lazy_container])
def test_lazy_fixture_container_state_preserves_identity(value):
    assert value is not nested_lazy_container
    assert value == [
        [1, expected_dict],
        [2, expected_list],
        [1, expected_tuple],
        {"nested": [1, expected_dict, 2]},
        {1: expected_dict},
        expected_dict,
        [1],
        [1],
    ]
    assert value[0] is not nested_lazy_container[0]
    assert value[3] is not nested_lazy_container[3]
    assert value[3]["nested"] is not nested_lazy_container[3]["nested"]
    assert value[4] is not nested_lazy_container[4]
    assert value[0][1] is value[3]["nested"][1] is value[4][1] is value[5] is expected_dict
    assert value[6] is not value[7]
    assert value[6] is not repeated_lazy_container
    assert value[7] is not repeated_lazy_container
    assert value[1][1] is expected_list
    assert value[2][1] is expected_tuple


@pytest.fixture
def data():
    return []


@fixture_class(name="some")
class Fixture:
    data: list[str]

    def __call__(self) -> list[str]:
        self.data.append("some_value")
        return self.data


@pytest.mark.parametrize("value", [[lf("some")]])
@pytest.mark.parametrize("value2", [True, False])
def test_fixture_classes(value, value2):
    assert value[0]() == ["some_value"]
