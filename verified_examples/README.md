# Google ADK 2.6.3 compatibility examples

These concise examples correspond to the runnable chapter demonstrations in
*The Complete Google Agent ADK Blueprint*. They are pinned to
`google-adk==2.6.3`, with Google GenAI constrained to `>=2.9,<3`. The setup and
import checks do not call a model or require credentials.

From the repository root:

```bash
./verified_examples/setup.sh
verified_examples/.venv/bin/python -m compileall -q verified_examples
```

Each chapter example and the pytest suite make real Gemini requests. Provide a
key only in your local shell or a managed secret store; never add it to this
repository, terminal output, or test fixtures. For an interactive shell, this
avoids putting the value in shell history:

The verified default is `gemini-3.5-flash`. Set `GOOGLE_ADK_MODEL` to test a
different available model without editing the examples.

```bash
read -rsp "Google API key: " GOOGLE_API_KEY && export GOOGLE_API_KEY
printf '\n'
verified_examples/.venv/bin/pytest -q verified_examples/tests
unset GOOGLE_API_KEY
```

Run an individual live example with the compatibility environment:

```bash
verified_examples/.venv/bin/python verified_examples/ch06_events_callbacks.py
```

GitHub Actions always performs API-key-free compilation, imports, test
collection, and dependency-version checks. Pull requests never receive model
credentials. Trusted pushes and manual runs execute the live suite only when a
`GOOGLE_API_KEY` repository secret is configured, and never print its value.
