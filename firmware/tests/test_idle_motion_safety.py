"""Source contracts for bounded autonomous idle motion."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
IDLE_MOTION = (ROOT / "main/stackchan/modifiers/idle_motion.h").read_text()


class TestIdleMotionSafety(unittest.TestCase):
    def test_every_idle_action_limits_yaw_and_pitch_steps(self):
        body = IDLE_MOTION.split("void perform_idle_motion", 1)[1]
        self.assertEqual(body.count("limitAutonomousStep(current.x"), 3)
        self.assertEqual(body.count("limitAutonomousStep(current.y"), 3)

    def test_tracking_return_to_center_is_step_limited(self):
        body = IDLE_MOTION.split("void perform_tracking_overlay", 1)[1].split(
            "static const char* profileName", 1
        )[0]
        self.assertIn("limitAutonomousStep(current.x, 0, 100)", body)
        self.assertIn("limitAutonomousStep(current.y, target_pitch, 60)", body)
        self.assertNotIn("getInt(100, 300)", body)

    def test_normal_profile_caps_autonomous_speed(self):
        profile = IDLE_MOTION.split("kProfileNormal =", 1)[1].split("};", 1)[0]
        self.assertIn("60, 120", profile)


if __name__ == "__main__":
    unittest.main()
