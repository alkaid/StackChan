"""Source contracts for CoreS3 dual-mic capture and AEC separation."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
CODEC = (ROOT / "main/hal/board/cores3_audio_codec.cc").read_text()
CODEC_HEADER = (ROOT / "main/hal/board/cores3_audio_codec.h").read_text()
DISPLAY = (ROOT / "main/hal/board/stackchan_display.cc").read_text()
XIAOZHI_PATCH = (ROOT / "patches/xiaozhi-esp32.patch").read_text()


class TestCoreS3AudioChannels(unittest.TestCase):
    def test_reference_capture_reads_all_es7210_tdm_slots(self):
        self.assertIn(
            ".channel = static_cast<uint8_t>(input_reference_ ? 4 : 2)",
            CODEC,
        )
        self.assertIn("I2S_TDM_SLOT0 | I2S_TDM_SLOT1", CODEC)
        self.assertIn("I2S_TDM_SLOT2 | I2S_TDM_SLOT3", CODEC)

    def test_tdm_frames_are_split_into_mic_mic_reference(self):
        # ES7210 TDM-I2S order is MIC1, MIC3, MIC2, MIC4. On CoreS3,
        # MIC3 is the speaker AEC tap, not the second physical microphone.
        self.assertIn("dest[out + 0] = raw_input_buffer_[raw + 0]", CODEC)
        self.assertIn("dest[out + 1] = raw_input_buffer_[raw + 1]", CODEC)
        self.assertIn("microphone_buffer_[mic + 0] = raw_input_buffer_[raw + 0]", CODEC)
        self.assertIn("microphone_buffer_[mic + 1] = raw_input_buffer_[raw + 2]", CODEC)

    def test_localizer_subscribes_to_physical_microphone_frames(self):
        self.assertIn("OnMicrophoneFrame", CODEC_HEADER)
        self.assertIn("audio_codec->OnMicrophoneFrame", DISPLAY)
        self.assertIn("if (audio_codec->input_reference())", DISPLAY)
        callback_hunk = XIAOZHI_PATCH.split(
            "ambient sound localizer hook", 1
        )[1].split("@@", 1)[0]
        self.assertIn("!codec_->input_reference()", callback_hunk)

    def test_reference_capture_keeps_speaker_on_shared_64_bit_frame(self):
        # Four 16-bit RX slots force the shared CoreS3 BCLK to 64 bits per
        # frame. AW88298 must therefore be opened for 32-bit stereo slots,
        # with the decoder's 16-bit mono PCM left-aligned into int32 samples.
        self.assertIn(
            ".bits_per_sample = static_cast<uint8_t>(input_reference_ ? 32 : 16)",
            CODEC,
        )
        self.assertIn("std::vector<int32_t> output_buffer_", CODEC_HEADER)
        self.assertIn("output_buffer_.resize(samples)", CODEC)
        self.assertIn(
            "static_cast<int32_t>(data[i]) * (1 << 16)",
            CODEC,
        )
        self.assertIn("output_buffer_.data()", CODEC)


if __name__ == "__main__":
    unittest.main()
