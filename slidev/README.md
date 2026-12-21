# Escape a Maze: slides

[Slidev](https://sli.dev) deck. `npm install`, then `npm run dev`; presenter view with notes is at <http://localhost:3030/presenter>.

## Present the build with a remote

`npm run build && npm run serve` serves `dist/` on port 3030 and keeps all devices in sync. Expose it with `tailscale serve --bg 3030`, then open `/` on the projector and `/presenter` or `/clicker` on the phone. There is no password: everyone who can reach the URL can control the slides.
