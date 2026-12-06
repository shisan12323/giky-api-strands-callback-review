# Review Giky callback delivery records with Strands Agents

This model-free Strands tool is for operators who already read callback delivery status for an existing [Giky API](https://gikyapi.com/) media task. It summarizes the delivered, pending and dead states from the response and suggests a single operator action. An empty array and an unrecognized delivery state each have distinct results. HTTP 401, 404 and 503 emit explicit error results with no successful delivery claim.

Use the response from the authorized `GET /v1/tasks/{id}/events` operation as described in the [Giky API docs](https://gikyapi.com/docs/). The tool takes the status code and the data array. Pass an empty array when the status is an error. For a 200 response with one delivered, one pending and one dead event, the output suggests reviewing the dead deliveries and returns only state counts.

On Python 3.10 or later, create a virtual environment and run:

    python -m pip install -r requirements.txt
    python verify.py

The fixture executes the real Strands decorated tool stream without an agent, AWS account, model, API key or proxy. It makes no API calls, ignores callback URLs and identifiers in the input, and has no send or replay action.
