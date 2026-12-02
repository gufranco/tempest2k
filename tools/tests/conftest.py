import pytest
from faker import Faker

FAKER_SEED = 1994


@pytest.fixture
def fake() -> Faker:
    generator = Faker()
    generator.seed_instance(FAKER_SEED)
    return generator
