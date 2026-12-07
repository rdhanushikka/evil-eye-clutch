# Evil-Eye Clutch: a voice journal you wear

A clutch shaped like an evil eye. Press the button on its edge and a perforated dome flips away from the blue eye, the eye starts listening and takes one photo through its pupil. Press again and it stops, saves, and the dome closes. Later, a laptop pulls the entries off over Wi-Fi, turns the speech into text on the laptop itself, and adds them to a journal page.

Built for an Interactive Devices class by Dhanushikka Ravichandiran (design, CAD, assembly) and Amar (firmware, electronics).

![The eye module closed and open, the clutch exploded, and the finished clutch from the front](clutch-P2/pictures/3_clutch.png)

## How it works

1. **Idle.** The dome covers the eye. The board is on and running its own small Wi-Fi network.
2. **Press the button.** The button lights up, the servo swings the dome behind the eye in about a third of a second, and recording starts. A moment later the camera in the pupil takes one photo.
3. **Press again.** The recording is saved to the microSD card as `entry_0001.wav` with `entry_0001.jpg` beside it, the light goes out, and the dome closes.
4. **Sync.** When the laptop joins the clutch's Wi-Fi, a script downloads each entry, transcribes it locally, adds the text and photo to the journal, and deletes the entry from the clutch. The audio is not kept.

The clutch has no clock, so each journal entry carries the time it was synced, not the time it was spoken.

## Hardware

| Part | Job |
|---|---|
| Seeed Studio XIAO ESP32S3 Sense | Controller, microphone, microSD slot and OV3660 camera. It sits inside the eye, with the lens as the pupil. |
| SG90-size micro servo | Turns the dome. |
| SparkFun Qwiic Button (red LED) | Record button on the clutch's top edge. |
| Adafruit USB Type-C breakout (downstream, with CC resistors) | Takes 5 V from the power bank's cable. |
| Slim 5000 mAh USB-C power bank (about 126 × 67 × 6.6 mm) | Lies flat behind the eye module. |
| microSD card, FAT32, up to 32 GB | Holds entries until the next sync. |

### Wiring

Six wires run from the XIAO inside the eye, through a groove in the eye's axle, to the rest of the clutch.

| XIAO pin | Goes to |
|---|---|
| 5V (labelled VUSB on the underside) | Breakout VBUS, servo red |
| GND | Breakout GND, servo brown, button black |
| 3V3 | Button red |
| D2 | Servo orange (signal) |
| D4 (SDA) | Button blue |
| D5 (SCL) | Button yellow |

![Complete wiring of the camera-eye version](clutch-P2/pictures/19_circuit_camera_eye.png)

The drawing shows the power joints on breadboard strips, which is how the circuit was first tested. In the built clutch the breadboard is gone: each group of wires in the table is twisted together, soldered and covered with heat-shrink.

**Power rule.** There is no protection diode on the 5 V line. Never plug a USB cable into the XIAO's own port while the 5 V wire from the breakout is connected. Disconnect that wire first, then flash.

## Firmware

The main sketch is [circuit-mvp/brooch_web/brooch_web.ino](circuit-mvp/brooch_web/brooch_web.ino).

- Board: `XIAO_ESP32S3` on the esp32 Arduino core, with **PSRAM set to OPI** (needed for full-size photos).
- Library: SparkFun Qwiic Button.
- Audio: 16 kHz, 16-bit mono WAV, up to 5 minutes per entry.

Build and upload with `arduino-cli`, from the `circuit-mvp` folder:

```bash
arduino-cli compile --fqbn esp32:esp32:XIAO_ESP32S3:PSRAM=opi brooch_web
```

```bash
arduino-cli upload -p /dev/cu.usbmodem101 --fqbn esp32:esp32:XIAO_ESP32S3:PSRAM=opi brooch_web
```

### Control page

The board runs a Wi-Fi network called `Brooch-Servo` (the password is `AP_PASS` at the top of the sketch). Join it and open `http://192.168.4.1` to:

- move the servo with a slider and save the current angle as the CLOSED or OPEN position,
- start and stop a recording without the physical button,
- take a test photo, and
- see and play the entries still on the card.

It also shows whether the button and the camera were found at start-up.

## The journal

[circuit-mvp/journal_sync.py](circuit-mvp/journal_sync.py) turns entries on the clutch into a journal on the laptop. It uses [faster-whisper](https://github.com/SYSTRAN/faster-whisper) with the `base.en` model, so nothing is sent to any service.

Set-up, once, from the project folder:

```bash
python3 -m venv .venv
```

```bash
.venv/bin/pip install -r requirements.txt faster-whisper
```

Run a transcription once while the laptop still has internet, so the model is downloaded. The laptop has no internet while it is on the clutch's Wi-Fi.

Then join `Brooch-Servo` and run:

```bash
.venv/bin/python circuit-mvp/journal_sync.py
```

| Option | What it does |
|---|---|
| (none) | Sync every entry on the clutch. |
| `--auto` | Quiet mode for a background job: exits silently if the clutch isn't reachable, and shows a macOS notification when entries arrive. |
| `--render` | Rebuild the journal page from saved entries, without the clutch. |
| `--clear` | Delete everything on the clutch's card without transcribing. This cannot be undone. |

The journal is written to `journal/` as `index.html`, `journal.md`, `entries.json` and a `photos/` folder. That folder is ignored by git, because it holds personal entries.

To sync automatically, run the script with `--auto` every minute from a macOS LaunchAgent. It does nothing until the laptop is on the clutch's Wi-Fi.

## Printed parts

All parts of the built clutch are in [clutch-P2/stl](clutch-P2/stl), with STEP copies in [clutch-P2/step](clutch-P2/step). There are no screws or glue in the mechanism.

| File | Part |
|---|---|
| `clutch_shell.stl` | Eye-shaped body, 200 × 132 × 52 mm, quilted front. Prints front face down. |
| `clutch_lid.stl` | Back lid. |
| `module_frame.stl` | Frame that carries the dome, the eye's axle and the servo. |
| `dome.stl` | Perforated dome that covers the eye. |
| `eye_cam_front.stl`, `eye_cam_back.stl` | The two halves of the hollow eye that holds the XIAO and camera. |
| `eye_cam_axle.stl` | Separate axle with the wire groove, pushed in from outside. |
| `wedge_pin_short.stl` | Two flat pins that lock the axle and the servo into the frame. |
| `arm_spacer_set.stl` | Spacers that set the dome's distance from the servo arm. |

`eye_axle.stl` and `wedge_pin.stl` are from the earlier solid-eye version and are not used in the built clutch.

The parts are generated with CadQuery:

```bash
cd clutch-P2 && ../.venv/bin/python build.py
```

```bash
cd clutch-P2 && ../.venv/bin/python eye_cam.py
```

`build.py` makes the shell, lid, frame and dome and checks them for collisions through the dome's whole swing. `eye_cam.py` makes the camera eye and checks its assembly path.

### Putting the eye together

![Assembly order of the camera eye](clutch-P2/pictures/16_camera_eye_steps.png)

1. Lay the dome face down and drop the eye's front half into it, pupil hole down.
2. Push the axle in from outside, through the dome's hub, flat side up.
3. Feed the six wires along the groove under the axle. Seat the XIAO on the back half's two tables with foam tape, camera folded on top so the lens sits in the pupil.
4. Click the back half on. Lower the whole thing into the frame and lock the axle and the servo with the two wedge pins.
5. Set the module against the shell's front wall, lay the power bank behind it, and close the lid.

More pictures of the design are in [clutch-P2/pictures](clutch-P2/pictures).

## Repository map

| Folder | Contents |
|---|---|
| `clutch-P2/` | The built design: CAD scripts, print files and pictures. |
| `circuit-mvp/` | Firmware, step-by-step hardware tests, and the journal scripts. |
| `firmware/` | Three small first-bring-up sketches: blink, mic and servo sweep. |
| `docs/` | Wiring and placement drawings from the brooch-sized stage. |
| `curved-visor-P1/` | Second prototype: brooch-sized curved visor. Superseded. |
| `evil-eye-brooch-P0/` and the CAD files in the root | First prototype: a flat rotating shutter jig. Superseded. |
| `concepts/` | Early concept images. |
| `PROJECT_HANDOFF.md` | Notes from the early design stage. |

## How the design got here

- **P0** was an oversized test jig with a flat mesh shutter rotating in its own plane. It showed the sweep worked but was nowhere near wearable.
- **P1** was a brooch with a curved mesh visor. The mechanism and the electronics could not both fit in something small enough to pin on.
- **P2**, this clutch, doubles the outline to 200 × 132 mm, so there is room for a rigid dome, a standard servo and a power bank. Moving the XIAO into the eye made the camera the pupil.

## Known limits

- The shell and lid were printed from catalogue dimensions for the button and power bank, not from measurements of the real parts.
- The XIAO sits slightly tilted on its tables inside the eye. The lens still lines up with the pupil.
- The servo can take a moment to respond to the first press after sitting idle.
- Transcription uses the small `base.en` model. Short or quiet entries can come out wrong.
