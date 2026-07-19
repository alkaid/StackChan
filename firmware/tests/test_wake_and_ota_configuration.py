"""Source contracts for wake continuation and deployment OTA settings."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
XIAOZHI_PATCH = (ROOT / "patches/xiaozhi-esp32.patch").read_text()
CMAKE = (ROOT / "CMakeLists.txt").read_text()
SDKCONFIG_DEFAULTS = (ROOT / "sdkconfig.defaults").read_text()


class TestWakeWordOpenChannel(unittest.TestCase):
    def test_idle_state_can_continue_when_audio_channel_is_already_open(self):
        continuation = XIAOZHI_PATCH.split(
            "void Application::ContinueWakeWordInvoke", 1
        )[1].split("@@", 1)[0]
        self.assertIn(
            "state != kDeviceStateConnecting && state != kDeviceStateIdle",
            continuation,
        )


class TestTtsPlaybackState(unittest.TestCase):
    def test_patch_keeps_upstream_speaking_transition_at_tts_start(self):
        self.assertNotIn(
            "-                    SetDeviceState(kDeviceStateSpeaking);",
            XIAOZHI_PATCH,
        )


class TestOtaConfiguration(unittest.TestCase):
    def test_ota_origin_is_injected_from_deployment_environment(self):
        self.assertIn("$ENV{XIAOZHI_PUBLIC_OTA_BASE_URL}", CMAKE)
        self.assertIn('${DOTTY_OTA_BASE_URL}/xiaozhi/ota/', CMAKE)
        self.assertIn('list(APPEND SDKCONFIG_DEFAULTS', CMAKE)

    def test_sdkconfig_has_no_deployment_specific_ota_url(self):
        self.assertNotIn('CONFIG_OTA_URL="http', SDKCONFIG_DEFAULTS)
        self.assertNotIn("192.168.1.67", SDKCONFIG_DEFAULTS)


if __name__ == "__main__":
    unittest.main()
