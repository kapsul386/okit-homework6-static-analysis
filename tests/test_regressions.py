from unittest.mock import Mock, create_autospec, patch

import pytest
import requests

from ru.hse.Account import Account
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse
from ru.hse.client.AccountManager import AccountManager
from ru.hse.client.ApiClient import ApiClient


def test_zero_session_can_register_and_logout():
    auth = create_autospec(IAuthorizationSource)
    data = create_autospec(IAccountDataSource)
    auth.register.return_value = OperationResponse(OperationResponse.SUCCEED, 0)
    auth.logout.return_value = OperationResponse(OperationResponse.SUCCEED)
    manager = AccountManager(auth, data)
    account = manager.register("zero-session", "sample")
    assert account is not None
    assert account.active_session == 0
    assert manager.logout(account)
    auth.logout.assert_called_once_with("zero-session", 0)


def test_unexpected_logout_code_is_wrapped_in_operation_exception():
    auth = create_autospec(IAuthorizationSource)
    data = create_autospec(IAccountDataSource)
    auth.login.return_value = OperationResponse(OperationResponse.SUCCEED, 1)
    auth.logout.return_value = OperationResponse(999)
    manager = AccountManager(auth, data)
    account = manager.login("user", "sample")
    assert not manager.logout(account)
    error = manager.get_exceptions()[-1]
    assert isinstance(error, OperationException)
    assert error.response.code == OperationResponse.INCORRECT_RESPONSE


@pytest.mark.parametrize("method", ["withdraw", "deposit", "get_balance"])
def test_balance_methods_reject_non_float_success_payload(method):
    data = create_autospec(IAccountDataSource)
    getattr(data, method).return_value = OperationResponse(
        OperationResponse.SUCCEED, "bad"
    )
    account = Account("user")
    account.init_data_storage(data)
    account.active_session = 1
    args = () if method == "get_balance" else (10.0,)
    result = getattr(account, method)(*args)
    assert result.code == OperationResponse.INCORRECT_RESPONSE


@pytest.mark.parametrize(
    "method,args,path",
    [
        ("withdraw", ("user", 1, 2.0), "/account/withdraw"),
        ("deposit", ("user", 1, 2.0), "/account/deposit"),
        ("get_balance", ("user", 1), "/account/balance"),
        ("register", ("user", "sample"), "/register"),
        ("login", ("user", "sample"), "/login"),
        ("logout", ("user", 1), "/account/logout"),
    ],
)
def test_http_requests_keep_tls_verification_and_timeout(method, args, path):
    with patch("ru.hse.client.ApiClient.requests.post") as post:
        post.return_value.text = "0"
        result = getattr(ApiClient("https://example.test"), method)(*args)
    assert result.code == OperationResponse.SUCCEED
    assert post.call_args.args == ("https://example.test" + path,)
    assert post.call_args.kwargs["timeout"] == 10
    assert post.call_args.kwargs.get("verify", True) is True


@pytest.mark.parametrize(
    "error,code",
    [
        (requests.ConnectionError("offline"), OperationResponse.CONNECTION_ERROR),
        (requests.Timeout("timeout"), OperationResponse.UNDEFINED_ERROR),
    ],
)
def test_http_errors_preserve_response_codes(error, code):
    with patch("ru.hse.client.ApiClient.requests.post", side_effect=error):
        result = ApiClient("https://example.test").get_balance("user", 1)
    assert result.code == code


@pytest.mark.parametrize("host", ["localhost; echo injected", "-c", "host\ncommand"])
def test_ping_rejects_command_injection(host):
    with patch("ru.hse.client.ApiClient.subprocess.run") as run:
        assert not ApiClient("https://example.test").ping(host, 1)
    run.assert_not_called()


def test_ping_retries_without_shell():
    with (
        patch("ru.hse.client.ApiClient.shutil.which", return_value="/usr/bin/ping"),
        patch("ru.hse.client.ApiClient.subprocess.run") as run,
    ):
        run.side_effect = [Mock(returncode=1), Mock(returncode=0)]
        assert ApiClient("https://example.test").ping("localhost", 2)
    assert run.call_count == 2
    assert run.call_args.args[0][-1] == "localhost"
    assert run.call_args.kwargs.get("shell", False) is False


def test_response_with_body_can_be_printed():
    response = OperationResponse(OperationResponse.UNDEFINED_ERROR, "details")
    assert str(response) == "UNDEFINED ERROR[details]"
    assert str(OperationException(response)) == str(response)


@pytest.mark.parametrize("text", ["bad", "-1", "0|2|not-base64", "0|bad|body"])
def test_malformed_wire_response_returns_error(text):
    assert OperationResponse.from_string(text).code == OperationResponse.UNDEFINED_ERROR


def test_nested_wire_response_roundtrip():
    original = OperationResponse(4, OperationResponse(5, "details|with|separator"))
    parsed = OperationResponse.from_string(original.to_result_string())
    assert parsed.code == 4
    assert parsed.body.code == 5
    assert parsed.body.body == "details|with|separator"
