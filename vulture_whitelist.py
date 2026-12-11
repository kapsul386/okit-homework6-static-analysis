"""Public API and dynamic unittest.mock attributes; see REPORT.md."""

from unittest.mock import Mock

from ru.hse.OperationResponse import OperationResponse
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.client.ApiClient import ApiClient
from ru.hse.client.Client import Client

Client
Client.get_account_manager
ApiClient.ping
IAuthorizationSource.ping

OperationResponse.ACCOUNT_MANAGER_RESPONSE
OperationResponse.NO_USER_INCORRECT_PASSWORD_RESPONSE
OperationResponse.UNDEFINED_ERROR_RESPONSE
OperationResponse.INCORRECT_SESSION_RESPONSE
OperationResponse.SUCCEED_RESPONSE
OperationResponse.NO_MONEY_RESPONSE
OperationResponse.ENCODING_ERROR_RESPONSE
OperationResponse.ALREADY_INITIATED_RESPONSE
OperationResponse.NULL_ARGUMENT_EXCEPTION

Mock.return_value
Mock.side_effect

# Called by pytest via autouse=True, not by a Python reference.
server_for_tests
