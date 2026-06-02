from launchcontrol.example_profiles import complete_launcher_example_profile
from launchcontrol.hardware_schema import empty_launcher_profile
from launchcontrol.launcher_analysis import analyze_launcher
from launchcontrol.system_matrix import build_system_matrix


def test_blank_profile_has_critical_path() -> None:
    profile = empty_launcher_profile()
    analysis = analyze_launcher(profile)
    matrix = build_system_matrix(profile, analysis)

    assert matrix.simulation_ready is False
    assert matrix.critical_path
    assert matrix.next_action.startswith("Complete")
    assert any(row.subsystem == "Launcher Frame" for row in matrix.rows)


def test_complete_example_builds_matrix() -> None:
    profile = complete_launcher_example_profile()
    analysis = analyze_launcher(profile)
    matrix = build_system_matrix(profile, analysis)

    assert matrix.overall_percent > 70.0
    assert any(row.subsystem == "Controller I/O" for row in matrix.rows)
    assert any(row.subsystem == "Fault Tests" for row in matrix.rows)
    assert matrix.next_action
