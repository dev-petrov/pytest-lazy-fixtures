import pytest

from pytest_lazy_fixtures import lf


@pytest.mark.parametrize(("first", "second"), [(lf("username"), lf("fixture1"))])
def test_lazy_fixture_id_order(request, first, second):
    assert request.node.name.endswith(f"-{first}-{second}]")


@pytest.mark.parametrize(("second", "first"), [(lf("fixture1"), lf("username"))])
def test_reversed_lazy_fixture_id_order(request, first, second):
    assert request.node.name.endswith(f"-{second}-{first}]")


@pytest.fixture(params=["plain", lf("fixture1")])
def mixed(request):
    return request.param


@pytest.mark.parametrize(("first", "second"), [(lf("mixed"), lf("username"))])
def test_lazy_fixture_after_plain_parameter(first, second):
    assert first in {"plain", "a", "b"}
    assert second == "Alessio"


@pytest.mark.parametrize(("first", "second"), [(lf("username"), lf("mixed"))])
def test_reversed_lazy_fixture_after_plain_parameter(first, second):
    assert first == "Alessio"
    assert second in {"plain", "a", "b"}
