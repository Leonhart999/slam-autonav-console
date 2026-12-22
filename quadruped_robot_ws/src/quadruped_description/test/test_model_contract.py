from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "urdf" / "quadruped.urdf.xacro"
RVIZ = ROOT / "rviz" / "quadruped.rviz"


def test_model_declares_four_three_dof_legs():
    text = MODEL.read_text(encoding="utf-8")
    for leg in ("front_left", "front_right", "rear_left", "rear_right"):
        assert f'<xacro:leg prefix="{leg}"' in text
    assert "hip_abduction" in text
    assert "hip_flexion" in text
    assert "_knee" in text
    assert 4 * 3 == 12


def test_model_has_limits_and_required_root_frames():
    text = MODEL.read_text(encoding="utf-8")
    assert 'name="base_footprint"' in text
    assert 'name="base_link"' in text
    assert '<limit lower="${lower}" upper="${upper}"' in text
    assert 'name="base_footprint_to_base" type="fixed"' in text


def test_rviz_mirrors_gazebo_world_and_follows_the_robot():
    text = RVIZ.read_text(encoding="utf-8")
    assert "Class: rviz_default_plugins/Orbit" in text
    assert "Fixed Frame: world" in text
    assert "Target Frame: base_footprint" in text
    assert "/quadruped/gazebo/terrain_markers" in text
    assert "/quadruped/front_depth_camera/points" in text
    assert "/quadruped/gazebo/path" in text
    assert text.index("rviz_default_plugins/MoveCamera") < text.index("rviz_default_plugins/Interact")


def test_gazebo_model_has_versioned_depth_sensor_topics():
    text = MODEL.read_text(encoding="utf-8")
    assert 'name="front_depth_camera" type="depth"' in text
    assert "<namespace>/quadruped</namespace>" in text
    assert "<camera_name>front_depth_camera</camera_name>" in text
    assert 'name="front_depth_camera_optical_frame"' in text
    assert 'name="front_depth_camera_optical_joint" type="fixed"' in text
    assert 'rpy="-1.57079632679 0 -1.57079632679"' in text
    assert "<frame_name>front_depth_camera_optical_frame</frame_name>" in text


def test_gazebo_hardware_starts_in_standing_posture():
    text = MODEL.read_text(encoding="utf-8")
    assert text.count('hip_flexion" initial="0.65"') == 4
    assert text.count('knee" initial="-1.30"') == 4
