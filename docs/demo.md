# CollegeBot search demo

From the repository root with the pinned dependencies installed, regenerate the public export and serve only the demo directory.

```sh
python -m scripts.export_demo > demo/policies.json
python -m http.server 8160 --bind 127.0.0.1 --directory demo
```

Open http://127.0.0.1:8160. The credit-to-audit example shows the exact registrar excerpt and opens its source revision. The summer refund example shows an insufficient-evidence response. Both examples replay precomputed Python answers. Other searches match all entered policy keywords against titles and text in the six fictional passages.

Searches run in the browser. The demo accepts up to 240 characters and eight valid searches per ten seconds per tab. The rate limit is a browser interaction control. The demo stores no queries and has no search API or analytics.
