# Evil-Eye Clutch: final project write-up

Interactive Device Design, Fall 2026. Team: Dhanushikka Ravichandiran and Ammar Syed. We worked on everything together: concept, CAD, 3D printing, assembly, firmware, electronics and soldering.

This page answers each item in the class's `FinalProject.md`, deliverable by deliverable and then rubric row by rubric row. Build instructions are in the [README](README.md).

> **Still to add before submitting** (the repository does not hold these, so they are marked `TO ADD` below):
> 1. The concept we handed in on November 9: timeline, parts list, fall-back plan.
> 2. Hand sketches and notes made without AI.
> 3. The test plan, and what we saw and heard from people who tried it.
> 4. Dhanu's reflection, in her own words.
> 5. The group work distribution questionnaire (a class form, not part of this repository).

---

## Deliverables

### 1. Concept

**Big idea.** A talisman that listens. The evil eye is a charm people already wear for protection. Ours opens when you press it: a perforated dome flips away from the blue eye, the eye records what you say and takes one photo through its pupil, and it closes again when you press a second time. The entries become a private journal on your laptop. Opening and closing the eye is the whole interface: open means it is listening, closed means it is not.

**Parts.** Listed in the [README hardware table](README.md#hardware).

**Timeline, as it happened** (dates from the git history and the journal's own log):

| Date | What |
|---|---|
| Nov 9 | Concept submitted in class. |
| Nov 27 | First commit: CAD for P0 (flat shutter jig) and P1 (curved-visor brooch). |
| Nov 29 | Firmware for button, servo, recording and the web control page. |
| Nov 30 | Clutch shell and lid generated (P2). |
| Dec 2 | Decided to move the board into the eye so the camera becomes the pupil. |
| Dec 3 | First two entries synced from the bench: voice plus photo, end to end. |
| Dec 7 | Breadboard replaced by soldered joints, shell printed, final presentation. 106 entries recorded by people in class. |
| Dec 14 | Write-up. |

`TO ADD: the original Nov 9 concept sheet, including the planned timeline and the fall-back plan.`

### 2. Functioning project

The core loop closes on the real hardware: button press → dome opens → recording starts → photo taken → second press → saved → dome closes → laptop syncs, transcribes and adds the entry to the journal. See [How it works](README.md#how-it-works).

| Closed | Open |
|---|---|
| ![The built clutch with the dome covering the eye](media/clutch_eye_closed.jpg) | ![The built clutch with the blue eye showing and the camera in its pupil](media/clutch_eye_open.jpg) |

What comes out at the other end is a journal entry on the laptop. This one was made by a classmate at the final presentation: the time it synced, how long they spoke, the photo taken through the pupil, and their words as text.

![A journal entry from the final presentation: a photo of a classmate giving two thumbs up, with the transcribed words below it](media/journal_entry.jpg)

### 3. Documentation of design process

Three prototypes, each kept in the repository with its files and notes:

| Stage | Folder | What it taught us |
|---|---|---|
| P0: flat rotating shutter | [evil-eye-brooch-P0](evil-eye-brooch-P0) | The sweep works, but the jig is far too big to wear. |
| P1: curved-visor brooch, 100 × 66 × 46 mm | [curved-visor-P1](curved-visor-P1), with its [design review](curved-visor-P1/DESIGN_REVIEW.md) | The mechanism and the electronics do not both fit in something small enough to pin on. |
| P2: clutch, 200 × 132 × 52 mm | [clutch-P2](clutch-P2) | Doubling the outline leaves room for a rigid dome, a standard servo and a power bank. |

**Verplank diagram.** From the idea down to the one control a person touches.

![Verplank diagram of the Evil-Eye Clutch: idea, metaphor, model, display, error, scenario, task, control](media/verplank.png)

**System architecture.** What talks to what, and over which wire.

![System architecture: Qwiic button over I2C and servo over PWM to the XIAO ESP32S3 Sense in the eye, powered by a power bank, syncing to the laptop over Wi-Fi](media/architecture.png)

The storyboard of the interaction is under [User experience](#project-selection-topic-motivation-user-experience-10). What we changed after testing is under [Evidence of iteration](#evidence-of-iteration-10) and [Test with users](#test-with-users-20).

Design pictures, in the order they were made, are in [clutch-P2/pictures](clutch-P2/pictures): parts and module (1 to 3), layout options (4 to 6), button mount (7), surface ideas (8 to 10), power wiring (11), servo arm (12), the camera-in-the-eye studies (13 to 18) and the final circuit (19). Earlier wiring and placement drawings are in [docs](docs). The early notes are in [PROJECT_HANDOFF.md](PROJECT_HANDOFF.md).

### 4. Archive of code and design files

Everything needed to rebuild it is in this repository.

| What | Where |
|---|---|
| Firmware | [circuit-mvp/brooch_web/brooch_web.ino](circuit-mvp/brooch_web/brooch_web.ino) |
| Step-by-step hardware tests | [circuit-mvp/tests](circuit-mvp/tests), [firmware](firmware) |
| Journal sync and transcription | [circuit-mvp/journal_sync.py](circuit-mvp/journal_sync.py) |
| CAD source (CadQuery) | [clutch-P2/build.py](clutch-P2/build.py), [clutch-P2/eye_cam.py](clutch-P2/eye_cam.py) |
| Print files | [clutch-P2/stl](clutch-P2/stl), [clutch-P2/step](clutch-P2/step) |
| Wiring | [README wiring table](README.md#wiring) and [the circuit drawing](clutch-P2/pictures/19_circuit_camera_eye.png) |
| Assembly order | [README: putting the eye together](README.md#putting-the-eye-together) |

### 5. Video of testing with people

| Video | What it shows |
|---|---|
| [Open and close](media/1_open_and_close.mp4) (6 s, Dec 6) | The clutch held up at the Makerlab: a press opens the eye, a second press closes it. |
| [Eye close-up](media/2_eye_close_up.mp4) (6 s) | The dome flipping away from the blue eye and back, in the hand. |
| [Presentation and journal](media/3_presentation_and_journal.mp4) (16 s, Dec 7) | The table at the final presentation, then the laptop with the journal page filling up with entries and their photos. |
| [Scrolling the journal](media/4_journal_scroll.mp4) (16 s) | A screen recording of the journal page for December 7: entry after entry made by classmates at the presentation, each with its photo and transcribed words. |

### 6. Reflections on process

#### Ammar's reflection

I learned a lot on this project, a lot of it hands-on stuff I had never done before. We learned how different plastics behave on the 3D printers, how 3D files go from a design to an actual print, laser cutting and engraving, and how to strip wire and solder. Basically all the handyman skills that go into building a real device, plus a lot of debugging.

On the technical side, we wrote the firmware that makes the clutch work: the button, the servo, the recording and the camera. We had to understand which wire goes where, and how to debug when a connection was off or something just stopped working. We also learned what it looks like to iterate when the design doesn't work the way you thought it would once the wires and hardware actually go in. The breadboard we planned around didn't fit in the shell, so on the last day we got rid of it and soldered every joint together instead, testing the motor after each one. It took up less room and nothing could come loose, so it held up on demo day.

The plan changed a lot too. We started with a brooch, then a bigger brooch, then a clutch, once we realized the servo, the board, the battery and all the wiring just weren't going to fit in something you pin on. The mechanism that moves the eye and the dome also kept getting bigger as we found mistakes in the design. Late in the build we moved the board into the eye itself, so the camera became the pupil.

Watching people use it was the best part. People really liked it, and a lot of them pressed the button twice just to watch the eye open and close. Honestly that was probably the coolest thing about it, and some people didn't care much about the recording or the picture at all. We also saw people move away before the photo was taken, because it takes a moment. You have to speak pretty loud or it doesn't pick you up, which shows in the log: a third of the 106 entries had no speech. Some people also got impatient waiting for their entry to sync to the laptop and show up in the journal.

#### Dhanu's reflection

The biggest lesson for me was about size. I wanted a small brooch you could pin on. A motor, a board and a battery would not fit in one, so the plan changed twice, and the project only worked once it became a clutch. I wish I had put the real parts on the table on day one, before drawing anything.

I also learned to measure the real part and not trust the numbers on a product page. The shell was designed around a small breadboard, and the one we actually had was bigger. On the last day we took the breadboard out and soldered every joint, testing the motor after each one. The shell and lid were printed from catalogue sizes for the button and the power bank too, not from the parts in my hand. When things still did not fit, we had to melt plastic and cut screws to make them fit, which made the build more interesting.

Some problems only show up when you use the thing. The camera sits upside down in the eye, and we only noticed when the photos appeared in the journal. We fixed it on the laptop by turning each photo around. The clutch also has no clock, so every entry carries the time it reached the laptop, not the time it was spoken.

Most of all, this project got me really interested in building more. Now that I have this skill, I see new solutions to everyday problems all around me, and I want to keep making things.

### 7. Group work distribution questionnaire

We split the work 50/50. We both worked on the concept, CAD, 3D printing, assembly, firmware, electronics and soldering, side by side the whole way.

---

## Rubric

### Planning (10%)

See the timeline under [Concept](#1-concept). The functional check-off loop (voice and photo from button press to journal page) was working on the bench by December 3, four days before the presentation. `TO ADD: the Nov 9 plan.`

### Project selection: topic, motivation, user experience (10%)

**Topic.** A wearable voice journal in the shape of an evil eye.

**Motivation.** Journaling apps ask you to take out a phone, unlock it and type. We wanted something you can speak to in a few seconds, that looks like jewellery and not like a gadget, and that makes it obvious to everyone nearby when it is recording. A covered eye cannot see or hear; an open one can.

**User experience.**

1. The clutch is closed. The dome covers the eye.
2. You press the button on the top edge. It lights up and the dome flips behind the eye in about a third of a second.
3. You speak. The eye takes one photo of what is in front of it.
4. You press again. The light goes out and the dome closes.
5. Later, at your laptop, the entry appears in your journal as text with its photo. The audio is not kept, and nothing leaves the laptop.

**Storyboard.**

![Storyboard of the clutch interaction: closed, press, open and listening, press again, journal entry on the laptop](media/storyboard.jpg)

### Exploration of ideas: sketches and notes, no AI (10%)

`TO ADD: hand sketches and notes.` The repository has only computer-made pictures. The one concept image in [concepts](concepts) was AI-generated and does not count for this row.

### Documentation of idea development (10%)

See [Documentation of design process](#3-documentation-of-design-process). The camera-eye decision is the clearest example of depth: [option mock](clutch-P2/pictures/13_camera_option_A_mock.png), [fit study](clutch-P2/pictures/14_camera_in_eye_study.png), [both eyes compared](clutch-P2/pictures/15_both_eyes.png), [assembly steps](clutch-P2/pictures/16_camera_eye_steps.png), [wire exit](clutch-P2/pictures/17_wire_exit.png), [stack](clutch-P2/pictures/18_camera_eye_stack.png).

### Functional interaction with human participants (10%)

The system is autonomous, not wizarded. At the final presentation on December 7, people in class pressed the button themselves. The journal logged **106 entries between 18:02 and 19:14**, 97 of them with a photo. The entries and photos are personal and show classmates, so they are kept out of this public repository.

Video: see [deliverable 5](#5-video-of-testing-with-people).

### Evidence of technical development (10%)

See [Archive of code and design files](#4-archive-of-code-and-design-files). All of it is in this repository: https://github.com/rdhanushikka/evil-eye-clutch

### Evidence of iteration (10%)

- **Form:** shutter jig → brooch → clutch (P0, P1, P2 above).
- **Eye:** a solid printed eye became a hollow two-part eye holding the board, so the camera lens is the pupil. This needed a new separate axle with a groove for six wires.
- **Wiring:** breadboard → soldered joints with heat-shrink, tested after each joint.
- **Firmware:** [button and servo only](circuit-mvp/brooch_mvp) → [Qwiic button](circuit-mvp/brooch_mvp_qwiic) → [web control page, recording, camera](circuit-mvp/brooch_web). File downloads and deletes are refused while a recording is in progress, so a sync cannot disturb an entry being made.
- **Journal:** two separate scripts (fetch, then transcribe) became one sync script that also runs by itself in the background.
- **After the presentation:** photos came out upside down, so the sync script now turns each one 180°.

### Test with users (20%)

**How.** At the final presentation on December 7, classmates used the clutch for about an hour. Every press was logged by the journal, so the numbers below come from the device itself.

`TO ADD: the test plan. What we told people, what we wanted to find out, and how many people tried it.`

**What the log shows.**

| | |
|---|---|
| Entries | 106 |
| Entries with a photo | 97 |
| Median length | 1.9 seconds |
| Entries under 3 seconds | 69 |
| Transcribed as "(no speech heard)" | 34 |
| Transcribed as the single word "you" | 18 |
| Entries of five words or more | 34 |
| Longest entry | 18 seconds, 75 words |

**What that tells us.**

- The mechanism held up: more than a hundred open and close cycles in an hour, with a photo on nine out of ten.
- About two thirds of the entries are too short to hold a sentence, and a third have no speech at all. The log cannot say why. `TO ADD: what we saw. Were people pressing twice just to watch the dome move?`
- On silence, the transcription model invents the word "you". Those 18 entries are an artefact of the model, not something anyone said.
- When people did speak for more than a few seconds, the text came out as sentences.

**What we would change next** (not built yet):

- Do not save an entry shorter than about two seconds, or at least leave it out of the journal.
- Drop entries where the model hears no speech, and filter the lone "you".

`TO ADD: what people said and did, and any quotes.` Video: see [deliverable 5](#5-video-of-testing-with-people).

### Communication and documentation of final design (10%)

- Text and drawings sufficient to rebuild it: [README](README.md).
- Photos and video of the finished clutch: [deliverable 2](#2-functioning-project) and [deliverable 5](#5-video-of-testing-with-people).
