# a3-hunt Worker Pack

Turn any idle machine into a search worker for our A3 code campaign.
Runs fully offline; only a found witness needs to be sent back.

## Setup (Termux on Android)
```
pkg install python clang -y
cp -r <this folder> + grind/a3/ side by side
cd worker-pack && chmod +x start.sh start-phone.sh
./start-phone.sh
```
## Setup (Linux PC)
```
cd worker-pack && chmod +x start.sh && ./start.sh 9 4 8 59 4
```
Arguments: N D W TARGET WORKERS (e.g. `./start.sh 9 4 4 66 4` for the a944 front).

## What it does
- Builds the deterministic graph and the tabu engine
- Runs hour-long searches with a fresh random seed each cycle, forever
- On FEASIBLE: verifies the witness independently and keeps it in `hunt/`
- Storage < 20 MB, network = 0 during search

## Send results back
Copy `hunt/` to a machine with git and:
```
git checkout -b hunt-finding && cp -r <worker>/hunt/* hunt/ && git add hunt
git commit -m "worker finding" && git push
```
Honesty rule: a witness is a *candidate* until verified by a second method in the main repo.
