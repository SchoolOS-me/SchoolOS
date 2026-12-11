import factory
from django.contrib.auth.hashers import make_password

from apps.accounts.constants import UserRole
from apps.accounts.models import User

from .. import constants, models


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    email = factory.Sequence(lambda n: f"user{n}@example.com")
    role = UserRole.SUPER_ADMIN
    is_active = True
    password = factory.LazyFunction(lambda: make_password("test-password"))

    class Params:
        admin = factory.Trait(is_staff=True, role=UserRole.SUPER_ADMIN)


class TenantFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = models.Tenant

    creator = factory.SubFactory(UserFactory)
    name = factory.Sequence(lambda n: f"Test Tenant {n}")
    type = constants.TenantType.DEFAULT
    billing_email = factory.LazyAttribute(lambda obj: obj.creator.email)


class TenantMembershipFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = models.TenantMembership

    user = factory.SubFactory(UserFactory)
    creator = factory.SelfAttribute("user")
    tenant = factory.SubFactory(TenantFactory)
    role = constants.TenantUserRole.OWNER
    is_accepted = False
    invitee_email_address = ""
