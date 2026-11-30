import io
import math
import struct
import wave
import pygame

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, Label


pygame.mixer.init()


def create_violin_sound(frequency):
    sample_rate = 22050
    duration = 2.5
    num_samples = int(sample_rate * duration)

    buffer = io.BytesIO()
    wav_file = wave.open(buffer, "wb")
    wav_file.setnchannels(1)
    wav_file.setsampwidth(2)
    wav_file.setframerate(sample_rate)

    attack_samples = int(num_samples * 0.15)
    release_samples = int(num_samples * 0.85)

    for i in range(num_samples):
        t = i / sample_rate

        # Slow bow fade-in n fade outt
        if i < attack_samples:
            envelope = i / attack_samples
        elif i < release_samples:
            envelope = 1.0
        else:
            envelope = 1.0 - ((i - release_samples) / (num_samples - release_samples))

        # Slight vibrato + bowed string harmonicss
        vibrato = math.sin(2 * math.pi * 5.5 * t) * 1.5
        f = frequency + vibrato

        w1 = math.sin(2 * math.pi * f * t)
        w2 = 0.5 * math.sin(2 * math.pi * (f * 2) * t)
        w3 = 0.25 * math.sin(2 * math.pi * (f * 3) * t)

        sample = 32767 * 0.25 * envelope * (w1 + w2 + w3)
        data = struct.pack("<h", int(sample))
        wav_file.writeframesraw(data)

    wav_file.close()
    buffer.seek(0)
    return pygame.mixer.Sound(file=buffer)


# 4 Violin Stringss (G3, D4, A4, E5)
vln_g = create_violin_sound(196.00)
vln_d = create_violin_sound(293.66)
vln_a = create_violin_sound(440.00)
vln_e = create_violin_sound(659.25)


class ViolinWidget(Vertical):

    DEFAULT_CSS = """
    ViolinWidget {
        width: 100%;
        height: 18;
        align: center middle;
    }

    #violin-label {
        width: 100%;
        content-align: center middle;
        color: #f92672;
        margin-bottom: 1;
    }

    #violin-row {
        width: 100%;
        height: 14;
        align: center middle;
    }

    .vln-column {
        width: 12;
        height: 14;
        align: center middle;
    }

    .violin-key {
        width: 10;
        height: 10;
        min-width: 10;
        background: #4a1525;
        color: white;
        border: solid #f92672;
    }

    .violin-key.active {
        background: #f92672;
        color: black;
    }
    """

    def compose(self) -> ComposeResult:
        yield Label("Violin Ready - Press U I O P to bow strings", id="violin-label")

        with Horizontal(id="violin-row"):
            with Vertical(classes="vln-column"):
                yield Button("G3", id="vln-g", classes="violin-key")
                yield Label("[ U ]", classes="hotkey-text")

            with Vertical(classes="vln-column"):
                yield Button("D4", id="vln-d", classes="violin-key")
                yield Label("[ I ]", classes="hotkey-text")

            with Vertical(classes="vln-column"):
                yield Button("A4", id="vln-a", classes="violin-key")
                yield Label("[ O ]", classes="hotkey-text")

            with Vertical(classes="vln-column"):
                yield Button("E5", id="vln-e", classes="violin-key")
                yield Label("[ P ]", classes="hotkey-text")

    def bow_string(self, name, btn_id, sound):
        button = self.query_one("#" + btn_id, Button)

       
        if "active" in button.classes:
            return

        sound.play()

        label = self.query_one("#violin-label", Label)
        label.update("Bowing Violin String: " + name)

        button.add_class("active")

        def reset_string():
            button.remove_class("active")

        self.set_timer(2.2, reset_string)

    def handle_key(self, key: str) -> None:
        if key == "u":
            self.bow_string("G3", "vln-g", vln_g)
        elif key == "i":
            self.bow_string("D4", "vln-d", vln_d)
        elif key == "o":
            self.bow_string("A4", "vln-a", vln_a)
        elif key == "p":
            self.bow_string("E5", "vln-e", vln_e)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        btn_id = event.button.id

        if btn_id == "vln-g":
            self.bow_string("G3", "vln-g", vln_g)
        elif btn_id == "vln-d":
            self.bow_string("D4", "vln-d", vln_d)
        elif btn_id == "vln-a":
            self.bow_string("A4", "vln-a", vln_a)
        elif btn_id == "vln-e":
            self.bow_string("E5", "vln-e", vln_e)