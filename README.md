# Desktop Buddies

Tiny pixel-art companions that live on your Windows desktop. They wander
across your screens, climb between monitors, chat and play with each other,
and get out of the way when you go fullscreen.

![Roxy](characters/roxy/preview.png)

## Important Note

The project is entirely vibe coded by Claude. 
I wrote exactly zero lines of this project.
Please do not use this project to judge my programming skills. 
All I wrote are the prompts. 
I mostly just specify the structure of the code (to maintain modularity of the characters).
And the relationship between the characters (my headcanon).
## Running it

You need **Windows** and **Python 3** (the standard install from python.org
includes tkinter, which is all it uses - no other packages).

Double-click `desktop_buddy.pyw`, or run:

```
pythonw desktop_buddy.pyw
```

To start them with Windows, put a shortcut to `desktop_buddy.pyw` in your
Startup folder (Win + R, then `shell:startup`).

## Playing with them

| | |
|---|---|
| **Click** | pet them (hearts!) |
| **Drag** | pick them up and throw them. Shake them and they get dizzy |
| **Double-click** | feed them |
| **Right-click** | menu: feed, come here, nap, tricks, add a buddy, send home |

They roam every monitor, climb up to stacked screens, chat, play tag, nap
together and leave things lying around. When a game or video goes
fullscreen, they move to another screen and sit down to watch: popcorn for
shows, cheering for games. During presentations and screen sharing they hide
completely. To teach them about your apps, edit `fullscreen_context.txt`
(window titles are only matched against its keywords, never saved).

## The buddies

Add any of them from the right-click menu (**Add a buddy**).

### Mochi, the tsundere cat
- Acts like she doesn't care. Pet her three times in a row and she melts
  ("purrr... you saw nothing").
- Scratches your screen, leaving claw marks that fade.
- Sneaks up beside your mouse and sits with her back to you.
- Sits up primly, flicks her tail and grooms her paw.
- Bats at toys lying around and knocks them off the edge of the screen.
- Sulks with her back to you after being shaken.
- Food: a bowl of cat food. Watches fullscreen apps sitting up.

### Nova, the cheerful android
- Hovers on a glow, scans things with her visor (sparks fly) and dances.
- Winks at you, hums little tunes, and gets starry-eyed with excitement.
- Scans the other buddies and reports what she finds.
- Food: RAM sticks.

### Echo, the self-aware robot
- Her face is a screen: big heart eyes, a beating heart, or a
  "Loading..." screen that always ends with you.
- Glitches now and then, leaving pink smears on your screen.
- Stares at you. A lot.
- Gets jealous when you pet someone else. She sulks at you, and only storms
  over to scare them off if it's someone she dislikes.
- Food: batteries.

### Milo, the nerd in a lab coat
- Blurts out fun facts. Right-click → **Tell me a fact**.
- Learns new facts from the internet in the background
  ([uselessfacts](https://uselessfacts.jsph.pl)) and remembers them.
- Tells facts to the other buddies, reads his book and sips coffee (with
  steam), and leaves his empty mug lying around.
- Besties with Roxy.
- Food: coffee.

### Biscuit, the golden retriever
- Best friends with everyone. (Not everyone is best friends back, but
  everyone likes him.)
- Ignore him for a while and he goes round every buddy asking for pets, then
  comes and sits up to beg you.
- Begs for treats when he's hungry.
- Plays fetch: right-click → **Throw a ball** and he brings it back to you.
- Gets the zoomies (leaving muddy paw prints), sits nicely with his tail
  wagging, and LOVES being shaken.
- Food: bones. Watches fullscreen apps sitting up.

### Roxy, the hip girl in pink
- Skates across the screen doing ollies and tricks, then parks her board
  and comes back for it later. Right-click → **Go skate!**
- Blows bubblegum bubbles until they pop. Right-click → **Blow a bubble**.
- Vibes to music, lowers her shades to wink at you, and flips her hair.
- Fist-bumps friends, and has a secret handshake with her bestie Milo.
- Acts unbothered, but keep petting her and she admits you're her favorite.
- Food: bubble tea.

### Hush, the owl librarian
- Always up top: she perches on the window you're using (riding along when
  you move it) or along the top of the screen, and swoops between them.
- **Strict mode:** open a distracting site in your browser and she flies to
  the tab and pecks its close button. The tab closes (with Ctrl+W, so
  Ctrl+Shift+T brings it back).
- **Gentle mode:** she sits on the tab and shakes her head at you until you
  leave it.
- Switch modes from her right-click menu (it's remembered). **How many tabs
  did you close?** keeps score.
- Which sites count is up to you: edit `characters/hush/distractions.txt`.
  It matches site names in the tab's title (browsers don't share a tab's
  address with other programs). Put one name per line, `ends:` for titles
  that end in a symbol (X is `ends: / x`), and anything under `[never]` is
  left alone. Edits work straight away.
- She only looks at the title of the tab in front of you, and never saves
  or sends it anywhere.
- Food: tea.

### All of them
- Wander across every monitor, climb up to stacked screens, chat, play tag,
  nap and cuddle together, and bump into each other.
- Relationships: besties, crushes, rivals. Love and dislike can be one-way
  or both ways, and they act on it.
- Get dizzy when you shake them, and each reacts in their own way afterwards.
- When something goes fullscreen they move to another screen and sit down
  to watch. They munch popcorn for shows and cheer for games, and hide
  completely during presentations and screen sharing.
- Remind you to take a break now and then.

## Making your own

Every buddy is a folder in `characters/` with its art, its lines and its
behaviours, so buddies can be shared by sharing a folder. Copy
`template_character/` to start a new one, and see
[CHARACTERS.md](CHARACTERS.md) for everything a character can do.

```
desktop_buddy.pyw        start here
buddyengine.py             the engine
buddyart.py                pixel-art helpers for drawing characters
tools/bake_sprites.py    rebuilds a character's sprites.json from its source.py
characters/              the buddies
template_character/      a starter buddy to copy
```

Only add characters from people you trust: a character's `.py` files run
when the buddies start.

## License

MIT - see [LICENSE](LICENSE). Use it, change it, share it.
