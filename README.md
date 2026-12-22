# MorseDash

![CLI Preview](assets/image.png)

Video Demo: _recording pending_

## Description:

MorseDash is a small CLI application in Python for working with Morse Code. It can encode plain text into morse, decode morse to text, and show on/off timing, and save a morse message as audible beeps in a wav file. 


## How to run:
```
pip install -r requirements.txt
python project.py
```

The main menu has 5 options: 
  *  Encode text
  * Decode Morse         
  * Timing sequence    
  * Save audio         
  * Quit 

When entering Morse code, separate letters with spaces and words with `/`. For example,    `... --- ...` means SOS. 

MorseDash supports the letters A to Z, the digits 0 to 9, and some common punctuation.

## Files
### `project.py`

It contains the whole program. 
MORSE_DICT maps each character to its code, and REVERSE is built from it for decoding.
  
* `encode` converts text to uppercase, splits it into words, and translates each character. Unsupported characters will raise a ValueError.

* `decode` turns Morse back into text. It raises an error if a code doesn't exist or a / is in the wrong place.
* `timing_sequence` converts Morse into a list of (is_on, units) pairs.
* `write_wav` uses that list to generate a mono, 16-bit WAV file with a sine wave tone.
* `show_screen`, `show_box`, `run_choice` and `run_menu` handle the interface.
* `main` starts the menu and exits if the user presses Ctrl+C/Ctrl+D or sends EOF without any traceback.

### `test_project.py`
 It contains the pytest tests. They cover encoding, decoding, empty input, invalid separators and codes, timing gaps, and WAV settings. One test reads the generated audio back and checks that its pattern of sound and silence matches the timing sequence.


 ## Design Choices 

 The timing follows the usual Morse rules:
- Dot: 1 unit of sound
- Dash: 3 units of sound
- Gap between symbols: 1 unit of silence
- Gap between letters: 3 units of silence
- Gap between words: 7 units of silence

 The length of a unit in seconds is `1.2 / WPM`, so the speed can be changed with a single setting.

 > Why `1.2/WPM`?
 Because words aren't the same length in Morse, you need a baseline to turn "words per minute" into a dot length. Radio operators standardized on the word PARIS, which adds up to 50 timing units (dots, dashes, and the gaps between them) So if you type PARIS once a minute (1 WPM), each unit has to be 60 / 50 = 1.2 seconds long. If we speed it up to WPM words a minute, and every unit shrinks by that factor: 1.2 / WPM seconds. At 15 WPM, that's 0.08 seconds per dot.

 I kept timing_sequence separate from write_wav. This means the timing logic can be tested  separately.

 The number of audio frames in each unit is rounded to the nearest whole number rather than always rounded down.  The tone has to be below half the sample rate (the Nyquist limit), or it won't record properly, so higher values are rejected.

 It rejects speeds so high that a unit would contain no frames.


 The menu, banner colors and result panels are built with the Rich library.