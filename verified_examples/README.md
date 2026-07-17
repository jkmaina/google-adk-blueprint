# Verified Google ADK 2.1 examples

These concise examples correspond to the runnable chapter demonstrations in
*The Complete Google Agent ADK Blueprint*. They are pinned to
`google-adk==2.1.0` and use `GOOGLE_API_KEY` from your local environment for
real Gemini calls. No API key is stored in this repository.

From the repository root:

```bash
./verified_examples/setup.sh
verified_examples/.venv/bin/pytest -q verified_examples/tests
```

Run an individual chapter example with the verified interpreter:

```bash
verified_examples/.venv/bin/python verified_examples/ch06_events_callbacks.py
```

Set `GOOGLE_API_KEY` before running examples that call Gemini. The test suite
uses controlled test responses and does not require an API key.
