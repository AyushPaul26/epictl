import copy
import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from typer.testing import CliRunner

from epictl.cli import app
from epictl.cli import mutators as cli_mutators
from epictl.client.data_directives import constants, mutators
from epictl.client.method_directives import constants as method_constants
from epictl.client.method_directives import mutators as method_mutators


@pytest.mark.parametrize("kind", [0, 1])
def test_create_table_directive_preserves_manifest_type(
    tmp_path, monkeypatch, kind
):
    subject = SimpleNamespace()
    subject.config = {"base_url": "https://example.invalid", "company": "TEST"}
    record = {"BpMethodCode": "Demo", "Source": "test"}
    table = {
        "returnObj": {
            "BpDirective": [],
            "BpArgument": [],
            "BpMethod": [
                dict.fromkeys(constants.BP_TABLE_METHOD_TEMPLATE_KEYS)
            ],
        },
    }
    subject.describe = Mock(return_value=[[record], table])
    monkeypatch.setattr(mutators, "get_table_columns", lambda *_: ([], []))

    def post(url, *, json):
        if url.endswith("/GetNewBpDirectiveEx"):
            row = dict.fromkeys(constants.NOT_IN_MANIFEST)
            row.update(
                RowMod="A",
                DirectiveID="fixture",
                DirectiveType=json["directiveType"],
            )
        elif url.endswith("/Update"):
            row = json["ds"]["BpDirective"][0]
        else:
            pytest.fail(f"Unexpected request to {url}")
        return SimpleNamespace(
            status_code=200,
            json=lambda: {"parameters": {"ds": {"BpDirective": [row]}}},
        )

    subject.session = Mock()
    subject.session.post.side_effect = post
    manifest = copy.deepcopy(constants.DATA_MANIFEST_FILE_DEFAULT)
    manifest["epictl"]["tableId"] = "fixture"
    manifest["bpmConfig"]["DirectiveType"] = kind
    path = tmp_path / "directive.json"

    _, created = mutators.EpiCtlClientDataDirectivesMutators.apply(
        subject, "bpm", manifest, path, "table", None
    )

    assert created
    first, second = subject.session.post.call_args_list
    assert first.kwargs["json"]["directiveType"] == kind
    assert (
        second.kwargs["json"]["ds"]["BpDirective"][0]["DirectiveType"] == kind
    )
    assert json.loads(path.read_text())["bpmConfig"]["DirectiveType"] == kind


def test_update_dispatches_standard_zero(tmp_path, monkeypatch):
    path = tmp_path / "directive.json"
    path.write_text(json.dumps({"epictl": {"parent_type": "table"}}))
    client = Mock()
    client.update.return_value = ({}, True)
    formatter = Mock()
    formatter.update.return_value = {"message": "Updated"}
    monkeypatch.setattr(cli_mutators, "get_epictl_client", lambda _: client)
    monkeypatch.setattr(cli_mutators, "get_epictl_cli", lambda _: formatter)

    result = CliRunner().invoke(
        app, ["update", "bpm", "--file", str(path), "--directiveType", "0"]
    )

    assert result.exit_code == 0, result.output
    assert client.update.call_args.kwargs["entity_data"]["DirectiveType"] == 0


@pytest.mark.parametrize("kind", [1, 2, 3])
def test_create_method_directive_uses_type_on_every_request(tmp_path, kind):
    manifest = copy.deepcopy(method_constants.METHOD_MANIFEST_FILE_DEFAULT)
    manifest["epictl"]["bomId"] = "fixture"
    manifest["bpmConfig"]["DirectiveType"] = kind
    record = {"BpMethodCode": "Demo", "Source": "test"}
    table = {"returnObj": {"BpDirective": [], "BpArgument": []}}

    def post(url, *, json):
        if url.endswith("/GetNewBpDirectiveEx"):
            row = dict.fromkeys(method_constants.NOT_IN_MANIFEST)
            row.update(
                RowMod="A",
                DirectiveID="fixture",
                DirectiveType=json["directiveType"],
            )
        elif url.endswith("/Update"):
            row = json["ds"]["BpDirective"][-1]
        else:
            pytest.fail(f"Unexpected request to {url}")
        return SimpleNamespace(
            status_code=200,
            json=lambda: {"parameters": {"ds": {"BpDirective": [row]}}},
        )

    subject = SimpleNamespace(
        config={"base_url": "https://example.invalid", "company": "TEST"},
        describe=Mock(return_value=[[record], table]),
        session=Mock(),
    )
    subject.session.post.side_effect = post
    path = tmp_path / "directive.json"
    method_mutators.EpiCtlClientMethodDirectivesMutators.apply(
        subject, "bpm", manifest, path, "bom", None
    )

    create, first_update, second_update = subject.session.post.call_args_list
    assert create.kwargs["json"]["directiveType"] == kind
    for call in (first_update, second_update):
        rows = call.kwargs["json"]["ds"]["BpDirective"]
        assert all(row["DirectiveType"] == kind for row in rows)
    assert json.loads(path.read_text())["bpmConfig"]["DirectiveType"] == kind


def test_cli_apply_uses_explicit_type_over_manifest(tmp_path, monkeypatch):
    path = tmp_path / "directive.json"
    path.write_text(
        json.dumps(
            {
                "epictl": {"parent_type": "table"},
                "bpmConfig": {"DirectiveType": 1},
            }
        )
    )
    client = Mock()
    client.apply.return_value = ({}, True)
    formatter = Mock()
    formatter.apply.return_value = {"message": "Applied"}
    monkeypatch.setattr(cli_mutators, "get_epictl_client", lambda _: client)
    monkeypatch.setattr(cli_mutators, "get_epictl_cli", lambda _: formatter)

    result = CliRunner().invoke(
        app, ["apply", "bpm", "--file", str(path), "--directive-type", "0"]
    )

    assert result.exit_code == 0, result.output
    assert (
        client.apply.call_args.kwargs["manifest_data"]["bpmConfig"][
            "DirectiveType"
        ]
        == 0
    )


@pytest.mark.parametrize("kind", [None, 0])
def test_cli_init_table_manifest_has_no_silent_type(
    tmp_path, monkeypatch, kind
):
    path = tmp_path / "directive.json"
    subject = SimpleNamespace(
        config={"company": "TEST"},
        describe=Mock(
            return_value=[
                [{"BpMethodCode": "Demo", "SysRowID": "fixture"}],
                {
                    "returnObj": {
                        "BpArgument": [
                            {"TypeInfo": '{"columns": [], "keyColumns": []}'},
                        ]
                    }
                },
            ]
        ),
    )
    client = SimpleNamespace(
        init_manifest=lambda **kwargs: (
            mutators.EpiCtlClientDataDirectivesMutators.init_manifest(
                subject, **kwargs
            )
        )
    )
    formatter = Mock()
    formatter.init_manifest.return_value = {"message": "Initialized"}
    monkeypatch.setattr(cli_mutators, "get_epictl_client", lambda _: client)
    monkeypatch.setattr(cli_mutators, "get_epictl_cli", lambda _: formatter)

    args = ["init-manifest", "table", "fixture", "--file", str(path)]
    if kind is not None:
        args.extend(["--directive-type", str(kind)])
    result = CliRunner().invoke(app, args)

    assert result.exit_code == 0, result.output
    assert json.loads(path.read_text())["bpmConfig"]["DirectiveType"] == kind


@pytest.mark.parametrize("kind", [None, False, "0", 2])
def test_invalid_table_type_is_rejected_before_any_write(tmp_path, kind):
    subject = SimpleNamespace(
        describe=Mock(return_value=[[{}], {"returnObj": {"BpDirective": []}}]),
        session=Mock(),
    )
    manifest = copy.deepcopy(constants.DATA_MANIFEST_FILE_DEFAULT)
    manifest["epictl"]["tableId"] = "fixture"
    manifest["bpmConfig"]["DirectiveType"] = kind
    path = tmp_path / "directive.json"

    with pytest.raises(ValueError, match="Data directive type"):
        mutators.EpiCtlClientDataDirectivesMutators.apply(
            subject, "bpm", manifest, path, "table", None
        )

    subject.session.post.assert_not_called()
    assert not path.exists()


def test_existing_table_directive_keeps_server_type(tmp_path):
    row = {"DirectiveID": "existing", "DirectiveType": 1, "Name": "Old"}
    subject = SimpleNamespace(
        config={"base_url": "https://example.invalid", "company": "TEST"},
        describe=Mock(
            return_value=[
                [{}],
                {"returnObj": {"BpDirective": [row]}},
            ]
        ),
        session=Mock(),
    )

    def post(url, *, json):
        assert url.endswith("/Update")
        updated = json["ds"]["BpDirective"][-1]
        assert updated["DirectiveType"] == 1
        assert updated["Name"] == "Changed"
        return SimpleNamespace(
            status_code=200,
            json=lambda: {"parameters": {"ds": {"BpDirective": [updated]}}},
        )

    subject.session.post.side_effect = post
    manifest = copy.deepcopy(constants.DATA_MANIFEST_FILE_DEFAULT)
    manifest["epictl"]["tableId"] = "fixture"
    manifest["bpmConfig"].update(
        DirectiveID="existing", DirectiveType=0, Name="Changed"
    )
    path = tmp_path / "directive.json"

    mutators.EpiCtlClientDataDirectivesMutators.apply(
        subject, "bpm", manifest, path, "table", None
    )

    assert subject.session.post.call_count == 1
    assert json.loads(path.read_text())["bpmConfig"]["DirectiveType"] == 1
