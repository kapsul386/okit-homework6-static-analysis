from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse


class Account:
    def __init__(self, login: str) -> None:
        self.storage: IAccountDataSource | None = None
        self.login = login
        self.active_session: int | None = None

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> int | None:
        return self.active_session

    def _connection_error(self) -> OperationResponse | None:
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE
        return None

    @staticmethod
    def _balance_response(
        response: OperationResponse,
        error_codes: tuple[int, ...],
        balance_codes: tuple[int, ...] = (OperationResponse.SUCCEED,),
    ) -> OperationResponse:
        if response.code in error_codes:
            return OperationResponse(response.code)
        if response.code == OperationResponse.UNDEFINED_ERROR:
            return response
        if response.code in balance_codes and isinstance(response.body, float):
            return OperationResponse(response.code, response.body)
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def withdraw(self, amount: float) -> OperationResponse:
        error = self._connection_error()
        if error is not None:
            return error
        storage, session = self.storage, self.active_session
        if storage is None or session is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        return self._balance_response(
            storage.withdraw(self.login, session, amount),
            (
                OperationResponse.CONNECTION_ERROR,
                OperationResponse.INCORRECT_SESSION,
                OperationResponse.NOT_LOGGED,
            ),
            (OperationResponse.SUCCEED, OperationResponse.NO_MONEY),
        )

    def deposit(self, amount: float) -> OperationResponse:
        error = self._connection_error()
        if error is not None:
            return error
        storage, session = self.storage, self.active_session
        if storage is None or session is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        return self._balance_response(
            storage.deposit(self.login, session, amount),
            (OperationResponse.CONNECTION_ERROR, OperationResponse.NOT_LOGGED),
        )

    def get_balance(self) -> OperationResponse:
        error = self._connection_error()
        if error is not None:
            return error
        storage, session = self.storage, self.active_session
        if storage is None or session is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        return self._balance_response(
            storage.get_balance(self.login, session),
            (
                OperationResponse.CONNECTION_ERROR,
                OperationResponse.NOT_LOGGED,
                OperationResponse.INCORRECT_SESSION,
            ),
        )

    def init_data_storage(self, accounts_data: IAccountDataSource | None) -> None:
        self.storage = accounts_data
