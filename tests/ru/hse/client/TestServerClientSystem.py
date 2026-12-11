import os
import shutil
import time
from pathlib import Path
from subprocess import Popen, TimeoutExpired  # nosec B404
from uuid import uuid4

import pytest
import requests

from ru.hse.OperationResponse import OperationResponse
from ru.hse.client.Client import Client


def _wait_api(process, timeout_s=20.0):
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError("Java server exited before its API became ready")
        try:
            response = requests.post(
                "http://127.0.0.1:7000/account/balance",
                json={"login": "readiness", "session": -1, "amount": 0.0},
                timeout=0.5,
            )
            result = OperationResponse.from_string(response.text)
            if (
                response.status_code == 200
                and result.code == OperationResponse.NOT_LOGGED
            ):
                return
        except requests.RequestException:
            time.sleep(0.1)
            continue
        time.sleep(0.1)
    raise RuntimeError("Java server API did not become ready within the timeout")


class TestServerClientSystem:
    @pytest.fixture(scope="module", autouse=True)
    def server_for_tests(self, tmp_path_factory):
        if os.getenv("SERVER_URL"):
            yield
            return
        java = shutil.which("java")
        if java is None:
            pytest.fail("Java 21 is required for system tests")
        jar = Path(__file__).resolve().parents[4] / "server/HomeTask04Java.jar"
        workdir = tmp_path_factory.mktemp("java-server")
        for dependency in jar.parent.glob("*.jar"):
            shutil.copy2(dependency, workdir / dependency.name)
        with (workdir / "server.log").open("w", encoding="utf-8") as log:
            # Only the supplied JAR is executed, using a resolved Java path, without a shell.
            process = Popen(  # nosec B603
                [java, "-jar", jar.name],
                cwd=workdir,
                stdout=log,
                stderr=log,
            )
            try:
                _wait_api(process)
                yield
            finally:
                process.terminate()
                try:
                    process.wait(timeout=10)
                except TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)

    def setup_method(self):
        self.client = Client(os.getenv("SERVER_URL", "http://localhost:7000"), None)

    def test_client_register_success(self):
        login = f"loginRegisterCorrect_{uuid4().hex[:16]}"
        account = self.client.register(login, "somePassword")
        assert account is not None
        # HSQLDB identity values start at zero; zero is a valid active session.
        assert account.active_session is not None
        assert self.client.logout(account)

    def test_client_login_success(self):
        login = f"loginCorrectForRelogin_{uuid4().hex[:16]}"
        account = self.client.register(login, "somePassword")
        self.client.logout(account)
        account = self.client.login(login, "somePassword")
        assert account is not None
        assert account.active_session is not None
        assert self.client.logout(account)
