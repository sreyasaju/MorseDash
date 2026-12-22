import wave
import pytest

from project import decode, encode, write_wav, timing_sequence


def test_encode():
    assert encode("SOS") == "... --- ..."
    assert encode("HELLO WORLD") == ".... . .-.. .-.. --- / .-- --- .-. .-.. -.."
    assert encode("MORSE CODE") == "-- --- .-. ... . / -.-. --- -.. ."
    assert encode("HELLO!") == ".... . .-.. .-.. --- -.-.--"


    with pytest.raises(ValueError):
        encode("INVALID CHARACTERS#")


def test_decode():
    assert decode("... --- ...") == "SOS"
    assert decode(".... . .-.. .-.. --- / .-- --- .-. .-.. -..") == "HELLO WORLD"
    assert decode("-- --- .-. ... . / -.-. --- -.. .") == "MORSE CODE"
    assert decode(".... . .-.. .-.. --- -.-.--") == "HELLO!"
    
    with pytest.raises(ValueError):
        decode("INVALID MORSE CODE")
        
def test_decode_empty_and_whitespace():
    assert decode("") == ""
    assert decode("   ") == ""
    assert decode("\t\n") == ""

def test_decode_invalid_separators():
    with pytest.raises(ValueError):
        decode("... /// ---")

    with pytest.raises(ValueError):
        decode("/ ...")

    with pytest.raises(ValueError):
        decode("... /")

def test_timing_sequence():
    morse = "... --- ..."
    expected_sequence = [
        (True, 1), (False, 1), (True, 1), (False, 1), (True, 1),
        (False, 3),
        (True, 3), (False, 1), (True, 3), (False, 1), (True, 3),
        (False, 3),
        (True, 1), (False, 1), (True, 1), (False, 1), (True, 1),
    ]
    assert timing_sequence(morse) == expected_sequence


def test_timing_sequence_with_word_gap():
    morse = "... --- ... / ... --- ..."
    expected_sequence = [
        (True, 1), (False, 1), (True, 1), (False, 1), (True, 1),
        (False, 3),
        (True, 3), (False, 1), (True, 3), (False, 1), (True, 3),
        (False, 3),
        (True, 1), (False, 1), (True, 1), (False, 1), (True, 1),
        (False, 7),
        (True, 1), (False, 1), (True, 1), (False, 1), (True, 1),
        (False, 3),
        (True, 3), (False, 1), (True, 3), (False, 1), (True, 3),
        (False, 3),
        (True, 1), (False, 1), (True, 1), (False, 1), (True, 1),
    ]
    assert timing_sequence(morse) == expected_sequence


def test_timing_sequence_with_trailing_spaces():
    morse = "... --- ... / ... --- ...   "
    expected_sequence = [
        (True, 1), (False, 1), (True, 1), (False, 1), (True, 1),
        (False, 3),
        (True, 3), (False, 1), (True, 3), (False, 1), (True, 3),
        (False, 3),
        (True, 1), (False, 1), (True, 1), (False, 1), (True, 1),
        (False, 7),
        (True, 1), (False, 1), (True, 1), (False, 1), (True, 1),
        (False, 3),
        (True, 3), (False, 1), (True, 3), (False, 1), (True, 3),
        (False, 3),
        (True, 1), (False, 1), (True, 1), (False, 1), (True, 1),
    ]
    assert timing_sequence(morse) == expected_sequence


def test_timing_sequence_with_empty_input():
    assert timing_sequence("   ") == []


def test_timing_sequence_with_invalid_morse():
    with pytest.raises(ValueError):
        timing_sequence("... --- ... / ... --- ... / INVALID")


def test_timing_sequence_with_invalid_morse_symbol():
    with pytest.raises(ValueError):
        timing_sequence("... --- ... / ... --- ... / ..-.-")

def test_write_wav_invalid_morse(tmp_path):
    out_path = tmp_path / "invalid.wav"

    with pytest.raises(ValueError):
        write_wav("... INVALID", str(out_path))

    assert not out_path.exists()

def test_write_wav(tmp_path):
    out_path = tmp_path / "sos.wav"
    frames = write_wav("... --- ...", str(out_path), wpm=20, frequency=600, sample_rate=44100)

    assert out_path.exists()
    assert frames > 0

    with wave.open(str(out_path), "rb") as wav_file:
        assert wav_file.getnchannels() == 1
        assert wav_file.getsampwidth() == 2
        assert wav_file.getframerate() == 44100
        assert wav_file.getnframes() == frames

    with pytest.raises(ValueError):
        write_wav("...", str(out_path), wpm=0)
    with pytest.raises(ValueError):
        write_wav("...", str(out_path), frequency=0)
    with pytest.raises(ValueError):
        write_wav("...", str(out_path), sample_rate=0)
    with pytest.raises(ValueError):
        write_wav("...", str(out_path), frequency=22050, sample_rate=44100)


def test_write_wav_matches_timing(tmp_path):
    morse = "... --- / . -"
    out_path = tmp_path / "pattern.wav"
    write_wav(morse, str(out_path), wpm=15, sample_rate=8000)

    # 1.2 / 15 seconds per unit, at 8000 frames per second
    unit_frames = 640

    expected = []
    for is_on, units in timing_sequence(morse):
        for _ in range(units):
            expected.append(is_on)

    actual = []
    with wave.open(str(out_path), "rb") as wav_file:
        while True:
            chunk = wav_file.readframes(unit_frames)
            if not chunk:
                break
            actual.append(any(chunk))

    assert actual == expected


def test_write_wav_high_wpm(tmp_path):
    out_path = tmp_path / "high_wpm.wav"

    with pytest.raises(ValueError):
        write_wav("...", str(out_path), wpm=1000000)

    assert not out_path.exists()