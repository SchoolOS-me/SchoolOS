from rest_framework import generics

from common.acl import policies
from .contact import ContactRequestSerializer


class ContactRequestAPI(generics.CreateAPIView):
    authentication_classes = ()
    permission_classes = (policies.AnyoneFullAccess,)
    serializer_class = ContactRequestSerializer
