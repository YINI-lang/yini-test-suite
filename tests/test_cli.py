# tests/test_cli.py
import pytest

from yini_test.cli import DEFAULT_CASES_ROOT, build_parser, main


def test_build_parser() -> None:
    # 1. Arrange.
    parser = build_parser()

    # 2. Act.
    args = parser.parse_args(
        [
            "smoke",
            "--adapter",
            "python",
            "adapter.py",
            "--input",
            "{input}",
            "--mode",
            "{mode}",
        ]
    )

    # 3. Assert.
    assert parser.prog == "yini-test-suite"
    assert args.suite == "smoke"
    assert args.strict is False
    assert args.show_progress is False
    assert args.cases_root is None
    assert args.adapter == [
        "python",
        "adapter.py",
        "--input",
        "{input}",
        "--mode",
        "{mode}",
    ]


def test_build_parser_accepts_golden_suite() -> None:
    parser = build_parser()
    args = parser.parse_args(
        [
            "golden",
            "--adapter",
            "python",
            "adapter.py",
        ]
    )

    assert args.suite == "golden"
    assert args.strict is False
    assert args.all_modes is False


def test_build_parser_accepts_all_modes() -> None:
    parser = build_parser()
    args = parser.parse_args(
        [
            "all",
            "--all-modes",
            "--adapter",
            "python",
            "adapter.py",
        ]
    )

    assert args.suite == "all"
    assert args.all_modes is True
    assert args.strict is False


def test_build_parser_accepts_show_progress() -> None:
    parser = build_parser()
    args = parser.parse_args(
        [
            "smoke",
            "--show-progress",
            "--adapter",
            "python",
            "adapter.py",
        ]
    )

    assert args.show_progress is True


def test_build_parser_accepts_cases_root_override(tmp_path) -> None:
    parser = build_parser()
    args = parser.parse_args(
        [
            "smoke",
            "--cases-root",
            str(tmp_path),
            "--adapter",
            "python",
            "adapter.py",
        ]
    )

    assert args.cases_root == tmp_path


def test_build_parser_help_starts_with_name_and_version() -> None:
    parser = build_parser()

    help_text = parser.format_help()
    help_lines = help_text.splitlines()

    assert help_lines[0] == "yini-test-suite 0.4.1rc1"
    assert help_lines[1].startswith("usage:")


def test_main_reports_default_suite_without_adapter_arguments(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # 1. Arrange.
    run_options: dict[str, object] = {}

    def fake_run_suite(**kwargs: object) -> int:
        run_options.update(kwargs)
        return 0

    monkeypatch.setattr("yini_test.cli.run_suite", fake_run_suite)
    argv = ["--adapter", "python", "-c", "adapter script contents"]

    # 2. Act.
    exit_code = main(argv)

    # 3. Assert.
    assert exit_code == 0
    assert run_options["cases_root"] == DEFAULT_CASES_ROOT
    assert run_options["options_text"] == "all --adapter python"
    assert run_options["adapter_tokens"] == argv[1:]


@pytest.mark.parametrize(
    ("argv", "exit_code"),
    [
        (["--help"], 0),
        (["--adapter"], 2),
        (["--strict", "--all-modes", "--adapter", "adapter"], 2),
    ],
    ids=["help", "missing-adapter-command", "conflicting-modes"],
)
def test_main_only_reports_options_for_a_valid_run(
    capsys: pytest.CaptureFixture[str], argv: list[str], exit_code: int
) -> None:
    # 1. Arrange.
    with pytest.raises(SystemExit) as exc_info:
        # 2. Act.
        main(argv)

    # 3. Assert.
    output = capsys.readouterr()
    assert exc_info.value.code == exit_code
    assert "Options used:" not in output.out
