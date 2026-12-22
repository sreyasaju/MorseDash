from rich.console import Console
from rich.panel import Panel
from rich.align import Align
from rich.prompt import Prompt
from rich.text import Text
import math
import struct
import wave

MORSE_DICT = {
    'A': '.-', 'B': '-...', 'C': '-.-.', 'D': '-..',
    'E': '.', 'F': '..-.', 'G': '--.', 'H': '....', 
    'I': '..', 'J': '.---', 'K': '-.-', 'L': '.-..', 
    'M': '--', 'N': '-.', 'O': '---', 'P': '.--.',
    'Q': '--.-', 'R': '.-.', 'S': '...', 'T': '-',
    'U': '..-', 'V': '...-', 'W': '.--', 'X': '-..-', 
    'Y': '-.--', 'Z': '--..',
    '1': '.----', '2': '..---', '3': '...--', 
    '4': '....-', '5': '.....', '6': '-....',
    '7': '--...', '8': '---..', '9': '----.',
    '0': '-----', ',': '--..--', '.': '.-.-.-', "'": '.----.',
    '?': '..--..', '/': '-..-.', '-': '-....-', ':': '---...',
    '(': '-.--.', ')': '-.--.-', '!': '-.-.--', '"': '.-..-.',
}


REVERSE = {code: char for char, code in MORSE_DICT.items()}

def encode(text):
    """Encode a text to morse code."""
    words = []

    for word in text.upper().split():
        letters = []
        for char in word:
            if char not in MORSE_DICT:
                raise ValueError(f"Character '{char}' cannot be encoded.")
            letters.append(MORSE_DICT[char])
        words.append(" ".join(letters))

    return " / ".join(words)

def decode(morse):
    """Decode morse code to text"""

    if not morse.strip():
        return ""

    words = morse.split("/")

    if any(not word.strip() for word in words):
        raise ValueError("Invalid word separator.")

    decoded_words = []

    for word in words:
        letters = []
        for code in word.split():
            if code not in REVERSE:
                raise ValueError(f"Morse code '{code}' cannot be decoded.")
            letters.append(REVERSE[code])
        # to prevent adding empty words incase there are trailing spaces.
        decoded_words.append("".join(letters))
    return " ".join(decoded_words)


def timing_sequence(morse):
    """
    Turn Morse code into a list (is_on, units) pairs using the standard timing.
    dot = 1 unit on
    dash = 3 units on
    gap btw symbols = 1 unit off
    gap btw letters = 3 units off
    gap btw words = 7 units off
    """
    sequence = []

    if not morse.strip():
        return []

    raw_words = morse.split("/")
    if any(not word.strip() for word in raw_words):
        raise ValueError("Invalid word separator.")

    words = [w.split() for w in raw_words]

    for word_index, letters in enumerate(words):
        if word_index>0:
            sequence.append((False, 7))  # gap between words

        for letter_index, code in enumerate(letters):
            if letter_index>0:
                sequence.append((False, 3))  # gap between letters

            if code not in REVERSE:
                raise ValueError(f"Morse code '{code}' cannot be decoded.")

            for symbol_index, symbol in enumerate(code):
                if symbol_index>0:
                    sequence.append((False, 1))  # gap between symbols

                if symbol == ".":
                    sequence.append((True, 1))  # dot
                elif symbol == "-":
                    sequence.append((True, 3))  # dash
                else:
                    raise ValueError(f"Invalid Morse code symbol: '{symbol}'")
    return sequence

def write_wav(morse, path, wpm=15, frequency=600, sample_rate=8000):
    """
    Write Morse code to the beeps in wav files.
    """

    if wpm <= 0:
        raise ValueError("Words per minute (wpm) must be greater than 0.")
    if frequency <= 0:
        raise ValueError("Frequency must be greater than 0.")
    if sample_rate <= 0:
        raise ValueError("Sample rate must be greater than 0.")
    if frequency >= sample_rate / 2: # because you need at least two samples per cycle!!
        raise ValueError("Frequency must be below half the sample rate.")

    
    unit_duration = 1.2/wpm
    unit_frames = round(unit_duration * sample_rate) # replaced int() with round() to prevent truncation.

    if unit_frames < 1:
        raise ValueError("WPM is too high for the selected sample rate. Reduce WPM or increase sample rate!")

    sequence = timing_sequence(morse)

    with wave.open(path, 'wb') as wav_file:
        wav_file.setnchannels(1)  # mono
        wav_file.setsampwidth(2)  # 2 bytes per sample
        wav_file.setframerate(sample_rate)


        sample_index = 0 #position across entire audio

        for is_on, units in sequence:

            total_frames = units*unit_frames
            audio_samples = bytearray()

            for i in range(total_frames):
                if is_on:
                    t = sample_index/sample_rate
                    sine_wave = int(32767.0*math.sin(2.0*math.pi*frequency*t))
                    audio_samples+=struct.pack('<h', sine_wave)
                else:
                    audio_samples+=struct.pack('<h', 0)
                sample_index += 1

            wav_file.writeframes(audio_samples)
    return sample_index

morse_dash_banner = r"""
 __  __                     _____            _     
|  \/  |                   |  __ \          | |    
| \  / | ___  _ __ ___  ___| |  | | __ _ ___| |__  
| |\/| |/ _ \| '__/ __|/ _ \ |  | |/ _` / __| '_ \ 
| |  | | (_) | |  \__ \  __/ |__| | (_| \__ \ | | |
|_|  |_|\___/|_|  |___/\___|_____/ \__,_|___/_| |_|

"""

LAVENDER = "#858cff"
BLUE = "#2de3ff"
CYAN = "#00f4e4"
GREEN = "#00f282"
PINK = "#ff9dca"

console = Console()


def show_screen(title):
    console.clear()
    console.print(Align.center(Text(morse_dash_banner, style=f"bold {LAVENDER}")))
    console.print(Align.center(Text(title, style=f"bold {LAVENDER}")))


def show_box(content, title, colour):
    panel = Panel(Text(content), title=title, border_style=colour, padding=(1, 4))
    console.print(Align.center(panel))


def run_choice(choice):
    titles = {
        "1": "Encode text",
        "2": "Decode Morse",
        "3": "Timing sequence",
        "4": "Save audio",
    }
    show_screen(titles[choice])

    if choice == "1":
        show_box("Type the text to encode", "Input", LAVENDER)
    else:
        show_box("Type the Morse code (use / between words)", "Input", LAVENDER)

    user_input = console.input(f"[bold {BLUE}]> [/]").strip()
    if not user_input:
        console.print("[bold red]Input cannot be empty.[/]")
        console.input("\nPress Enter to continue...")
        return

    try:
        if choice == "1":
            result = encode(user_input)
        elif choice == "2":
            result = decode(user_input)
        elif choice == "3":
            result = str(timing_sequence(user_input))
        else:
            path = Prompt.ask("File name", default="output.wav")
            wpm = int(Prompt.ask("Words per minute", default="15"))
            frequency = int(Prompt.ask("Frequency (Hz)", default="600"))
            write_wav(user_input, path, wpm, frequency)
            result = f"Audio saved to {path}"

        show_box(result, "Result", GREEN)
    except (ValueError, OSError) as error:
        show_box(str(error), "Error", PINK)

    console.input("\nPress Enter to return to the menu...")

def run_menu():
    menu = "\n".join([
        "[1] Encode text",
        "[2] Decode Morse",
        "[3] Timing sequence",
        "[4] Save audio",
        "[5] Quit",
    ])

    while True:
        show_screen("Main Menu")
        show_box(menu, "Menu", CYAN)
        choice = console.input(f"[bold {BLUE}]Enter choice [1-5]: [/]").strip()

        if choice == "5":
            console.print(Align.center(Text("Goodbye!", style=f"bold {GREEN}")))
            break
        if choice in ("1", "2", "3", "4"):
            run_choice(choice)
        else:
            console.print(
                "[bold red]Invalid choice. Please enter a number from 1 to 5.[/]"
            )
            console.input("\nPress Enter to continue...")


def main(): 
    try:
        run_menu()
    except (KeyboardInterrupt, EOFError):
        console.print("\nGoodbye!", style=f"bold {GREEN}")

if __name__ == "__main__":
    main()