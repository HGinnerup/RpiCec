# RpiCec

Control a Raspberry Pi with the remote you already have for your TV.

A Pi plugged into a TV usually needs a keyboard or a separate remote to be navigated.
Most TVs, though, pass their own remote's button presses on to the connected device over HDMI-CEC.
RpiCec listens for those presses and turns them into ordinary keyboard keys on the Pi, so a media player or any keyboard-driven program on the Pi can be used from the sofa with the TV remote.

It is for anyone running a Pi as a media box or kiosk on a TV with CEC enabled.
It is one small Python script with no daemon or configuration file: what each button does is a few lines you edit.

## How it works

```mermaid
flowchart LR
    R[TV remote] -->|infrared| TV
    TV -->|HDMI-CEC key press| C["cec-client<br/>(libcec)"]
    C -->|TRAFFIC log lines<br/>on stdout| M[main.py]
    M -->|key press| K["keyboard library<br/>(Pi's input)"]
```

1. `cec-client` from libcec talks to the Pi's HDMI-CEC hardware and logs every CEC frame it sees as a `TRAFFIC` line, such as `TRAFFIC: [  16533]  >> 04:44:01`.
2. `main.py` reads those lines from standard input and decodes the frame's bytes: the first holds the source and destination addresses, the second the opcode.
3. A *User Control Pressed* frame (opcode `0x44`) carries the remote button as its third byte, which is decoded into a named key (`UP`, `SELECT`, `MEDIA_PLAY`, …) from the CEC key-code table in the script.
4. `on_key_pressed` prints the key and sends the matching key press to the Pi through the [`keyboard`](https://pypi.org/project/keyboard/) library.

Keeping the CEC side in `cec-client` and only parsing its output keeps the script free of native bindings: it runs on a plain Python install.

## Requirements

- A Raspberry Pi (or another Linux machine with HDMI-CEC support in libcec) connected to the TV by HDMI.
- A TV with HDMI-CEC turned on; makers give it their own names, such as Anynet+, Simplink or Bravia Sync.
- `cec-client` from libcec; on Raspberry Pi OS and Debian it is in the `cec-utils` package.
- Python 3 and the `keyboard` package.
- Root: the `keyboard` library needs it on Linux to send key presses.

## Install

```sh
sudo apt install cec-utils python3-pip
git clone https://github.com/HGinnerup/RpiCec.git
cd RpiCec
sudo pip install keyboard
```

On a Python install that refuses system-wide `pip` installs, install `keyboard` in a virtual environment and run that environment's `python` with `sudo` instead.

## Use

Pipe `cec-client`'s traffic log into the script:

```sh
cec-client -d 8 | sudo python3 main.py
```

`-d 8` limits `cec-client`'s log to CEC traffic, which is all the script reads.
Each button press is printed as it is handled, for example:

```
CEC Key Press Listener Started
Reading from console input...

[KEY PRESSED] UP (0x01)
[KEY PRESSED] SELECT (0x00)
```

Stop it with Ctrl+C.

### Buttons

| TV remote button | Key sent on the Pi |
| --- | --- |
| Up, Down, Left, Right | arrow keys |
| OK / Select | Enter |
| Exit | Esc |
| Play | play/pause media |
| Rewind | previous track |
| Fast forward | next track |

Every other button the script knows is printed but sends nothing.

### Change what a button does

Edit `on_key_pressed` in [`main.py`](main.py).
It gets the button as a `CecKeyCode` (the full list, with numbers, coloured buttons and media keys, is at the top of the file), and `keyboard.send` takes any key or combination the `keyboard` library knows, such as `"space"` or `"ctrl+q"`:

```python
elif key_code == CecKeyCode.COLOUR_RED:
    keyboard.send("ctrl+q")
```

## Limits

- Only button presses are handled; button releases are ignored, so a program on the Pi sees a tap, never a held key.
- A button code missing from the `CecKeyCode` table stops the script with an error.
- Other CEC traffic, such as power and source messages, is printed as `Unhandled OP code` and otherwise ignored.
- Which buttons a TV passes on over CEC is up to the TV; many send only navigation and media keys.

## License

[MIT](LICENSE).
