# The Night Depot

A small Zork-like text adventure. You wake on a service landing in a mothballed transit depot. The last tram is still waiting. So is everything else.

This is an original map and original prose. It is not Infocom's Zork.

## Play

Python 3.10+ is enough. No extra packages.

```bash
python3 play.py
```

or:

```bash
python3 -m adventure
```

Type commands at the `>` prompt. `HELP` lists them. `QUIT` leaves.

## Example commands

```
look
examine fountain
south
take lantern
go east
inventory
use key on gate
insert ticket in reader
```

Directions also work as `n`, `s`, `e`, `w`.

## How to win (light spoilers)

Explore every room. Read signs. Look closely at furniture that seems too ordinary. You will need light, a way through a locked gate, and something the tram still accepts. The depot tells the truth if you ask the right objects.

## Tests

```bash
python3 -m unittest discover -s tests
```
