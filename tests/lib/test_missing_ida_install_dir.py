"""The error when ida-install-dir in ida-config.json does not exist gives the reason and the path (#514)."""

import json

import pytest
from click.testing import CliRunner
from fixtures import PLUGINS_DIR

from hcli.main import cli


@pytest.mark.parametrize(
    ("args", "exit_code"),
    [
        (["plugin", "--repo", str(PLUGINS_DIR), "list"], 1),
        (["plugin", "--repo", str(PLUGINS_DIR), "search"], 1),
        (["ida", "set-default"], 0),
    ],
)
def test_message_names_the_missing_install_dir(tmp_path, args, exit_code):
    # the brackets must not be read as Rich markup
    install_dir = tmp_path / "IDA [old] 9.2"
    config = {"Version": 1, "Paths": {"ida-install-dir": str(install_dir)}}
    (tmp_path / "ida-config.json").write_text(json.dumps(config), encoding="utf-8")
    env = {
        "HCLI_IDAUSR": str(tmp_path),
        "HCLI_CURRENT_IDA_INSTALL_DIR": None,
        "HCLI_CURRENT_IDA_PLATFORM": None,
        "HCLI_CURRENT_IDA_VERSION": None,
        "IDADIR": None,
    }

    result = CliRunner().invoke(cli, args, env=env)

    assert result.exit_code == exit_code
    # Rich wraps the message at the console width
    message = f"ida-config.json invalid: ida-install-dir doesn't exist: {install_dir}"
    assert "".join(message.split()) in "".join(result.output.split())
