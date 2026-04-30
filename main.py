import sys
import re
import keyboard
from enum import Enum

class CecFrameAddress(Enum):
    TV = 0x0
    RECORDING1 = 0x1
    RECORDING2 = 0x2
    TUNER1 = 0x3
    PLAYBACK1 = 0x4
    AUDIO_SYSTEM = 0x5
    TUNER2 = 0x6
    TUNER3 = 0x7
    PLAYBACK2 = 0x8
    PLAYBACK3 = 0x9
    TUNER4 = 0xA
    PLAYBACK4 = 0xB
    RESERVED_C = 0xC
    RESERVED_D = 0xD
    RESERVED_E = 0xE
    UNREGISTERED = 0xF

class CecOpCodes(Enum):
    KEY_PRESSED = 0x44
    KEYS_RELEASED = 0x45

class CecKeyCode(Enum):
    """CEC Remote Control Key Codes"""

    # Navigation
    SELECT = 0x00
    UP = 0x01
    DOWN = 0x02
    LEFT = 0x03
    RIGHT = 0x04

    RIGHT_UP = 0x05
    RIGHT_DOWN = 0x06
    LEFT_UP = 0x07
    LEFT_DOWN = 0x08

    CHANNEL_UP = 0x30
    CHANNEL_DOWN = 0x31

    INFO_MENU = 0x35
    OTHER_TV_GUIDE = 0x53

    ROOT_MENU = 0x09
    SETUP_MENU = 0x0A
    CONTENTS_MENU = 0x0B
    FAVORITE_MENU = 0x0C
    EXIT = 0x0D

    # Coloured buttons
    COLOUR_BLUE = 0x71
    COLOUR_RED = 0x72
    COLOUR_GREEN = 0x73
    COLOUR_YELLOW = 0x74


    # Numbers
    NUMBER_0 = 0x20
    NUMBER_1 = 0x21
    NUMBER_2 = 0x22
    NUMBER_3 = 0x23
    NUMBER_4 = 0x24
    NUMBER_5 = 0x25
    NUMBER_6 = 0x26
    NUMBER_7 = 0x27
    NUMBER_8 = 0x28
    NUMBER_9 = 0x29

    # Media
    MEDIA_PLAY = 0x44
    MEDIA_STOP = 0x45
    MEDIA_PAUSE = 0x46
    MEDIA_RECORD = 0x47
    MEDIA_REWIND = 0x48
    MEDIA_FORWARD = 0x49

    # Other
    SUBTITLE = 0x51
    TEXT = 0x76

def on_key_pressed(key_code: CecKeyCode):
    """Handle key press events. Customize this function to react to specific keys."""
    
    # Add your custom logic here
    print(f"[KEY PRESSED] {key_code.name} (0x{key_code.value:02x})")
    
    # Example reactions to specific keys:
    if key_code == CecKeyCode.SELECT:
        keyboard.send("enter")
    elif key_code == CecKeyCode.LEFT:
        keyboard.send("left")
    elif key_code == CecKeyCode.RIGHT:
        keyboard.send("right")
    elif key_code == CecKeyCode.UP:
        keyboard.send("up")
    elif key_code == CecKeyCode.DOWN:
        keyboard.send("down")
    elif key_code == CecKeyCode.EXIT:
        keyboard.send("esc")

    elif key_code == CecKeyCode.MEDIA_PLAY:
        keyboard.send("play/pause media")
    elif key_code == CecKeyCode.MEDIA_REWIND:
        keyboard.send("previous track")
    elif key_code == CecKeyCode.MEDIA_FORWARD:
        keyboard.send("next track")



def process_cec_line(line: str):
    """Parse a CEC traffic line and extract key codes."""
    # Match pattern: TRAFFIC: [...] >> 04:44:XX or << 04:44:XX
    match = re.search(r'TRAFFIC:.*[<>]{2}\s+([\da-f:]+)', line)
    if not match:
        return None
    
    hex_data = match.group(1)
    bytes_str_list = hex_data.split(':')
    bytes_list = [int(x, 16) for x in bytes_str_list]

    if len(bytes_list) == 1:
        return None

    # Addresses to match CECFrameAddress
    routing_byte = bytes_list[0]
    source:CecFrameAddress      = bytes_list[0] & 0xF0 >> 4
    destination:CecFrameAddress = bytes_list[0] & 0x0F

    opCode:CecOpCodes = bytes_list[1]


    if opCode == CecOpCodes.KEY_PRESSED.value:
        on_key_pressed(CecKeyCode(bytes_list[2]))
    elif opCode == CecOpCodes.KEYS_RELEASED.value:
        pass
    else:
        print("Unhandled OP code: " + bytes_str_list[1])
    
    return None

def main():
    print("CEC Key Press Listener Started")
    print("Reading from console input...\n")
    
    try:
        while True:
            line = sys.stdin.readline()
            if not line:
                break
            
            process_cec_line(line)
    
    except KeyboardInterrupt:
        print("\n\nListener stopped.")

if __name__ == "__main__":
    main()