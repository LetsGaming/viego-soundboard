# Viego Soundboard

A soundboard for a Viego cosplay. The server (for example a Raspberry Pi hidden
in the costume, connected to a speaker) plays the sounds. Any phone on the same
network is the remote control at `http://<server-ip>:5000`.

The server, player and web app come from the
[soundboard_framework](https://github.com/LetsGaming/soundboard_framework)
package. This repository holds the character configuration.

## No audio is included

The voice lines, effects and music belong to Riot Games. This repository does
not contain them. `download_sounds.py` fetches the English files from the
[League of Legends Wiki](https://wiki.leagueoflegends.com/en-us/Viego/Audio)
to your own machine. Use them for yourself. Do not redistribute or commit them.
The wiki's license does not cover Riot's audio.

## Setup

```bash
python -m venv venv && source venv/bin/activate   # optional
pip install -r requirements.txt
python download_sounds.py
python run.py
```

Open `http://<server-ip>:5000` on your phone and add it to the home screen.

On a Raspberry Pi, `sounddevice` also needs `sudo apt install libportaudio2`.

Set `SOUNDBOARD_HOST` (default `0.0.0.0`) and `SOUNDBOARD_PORT` (default
`5000`) to change where the server listens. Anyone on that network can control
it, so use a network that you trust, such as your own hotspot.

## Your own sounds

Put `.ogg` files in `sounds/<language>/<category>/`, or in `sounds/music/` for
audio without a language. Add a `title` and `description` in
`sounds/sounds_metadata.json` if you want. The download script covers English
only. Files that already exist are not replaced.

## Autostart

```ini
[Unit]
Description=Viego Soundboard
After=network.target sound.target

[Service]
WorkingDirectory=/home/pi/viego-soundboard
ExecStart=/home/pi/viego-soundboard/venv/bin/python run.py
Restart=always

[Install]
WantedBy=multi-user.target
```

## Legal

Viego Soundboard was created under Riot Games' "Legal Jibber Jabber" policy
using assets owned by Riot Games. Riot Games does not endorse or sponsor this
project.

This is a free fan project. It is not for commercial use.
