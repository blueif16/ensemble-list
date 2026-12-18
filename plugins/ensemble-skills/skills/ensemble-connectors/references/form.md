# connector.json, field by field

`ensemble connectors check` names every mistake at once, with what to write instead. This page says what each field is for.

## From a curl command to a connector

The service's page shows this call, which makes speech from text. The answer names a job, and the job's address gives the sound when it is done:

```
curl https://api.example.com/v1/speech \
  -H "Authorization: Bearer $EXAMPLE_KEY" -H "Idempotency-Key: 8f1c…" \
  -d '{"model": "voice-2", "text": "Hello there", "voice": "ava", "format": "mp3"}'

→ {"id": "sp_123", "status": "queued"}

curl https://api.example.com/v1/speech/sp_123 -H "Authorization: Bearer $EXAMPLE_KEY"

→ {"id": "sp_123", "status": "done", "audio": {"url": "https://cdn.example.com/sp_123.mp3"}, "cost": 0.02}
```

The connector:

```json
{
  "id": "example-voice",
  "name": "Example Voice",
  "line": "Reads text aloud in one of the service's voices",
  "page": "https://example.com/",
  "url": "https://api.example.com/v1",
  "key": { "header": "Authorization", "value": "Bearer {key}", "says": "An API key of your Example account" },
  "once": "Idempotency-Key",
  "wait": {
    "id": ["id"],
    "path": "/speech/{id}",
    "done": { "status": "done" },
    "failed": { "status": ["failed", "canceled"] },
    "every": 3,
    "most": 600
  },
  "tools": [
    {
      "name": "speak",
      "title": "Read text aloud",
      "description": "Makes a spoken recording of the text and saves it as a sound file in the working folder. Takes 10 to 60 seconds.",
      "spends": true,
      "inputSchema": {
        "type": "object",
        "properties": {
          "text": { "type": "string", "maxLength": 5000, "description": "What is said, as it should be spoken." },
          "voice": { "type": "string", "enum": ["ava", "ben", "cleo"], "default": "ava", "description": "ava is calm, ben is warm, cleo is bright." }
        },
        "required": ["text"],
        "additionalProperties": false
      },
      "request": {
        "method": "POST",
        "path": "/speech",
        "timeout": 120,
        "body": { "model": "voice-2", "text": "{text}", "voice": "{voice}", "format": "mp3" }
      },
      "waits": true,
      "files": { "from": "audio.url", "folder": "speech" },
      "gives": ["cost"]
    }
  ]
}
```

What happened on the way:

- The address up to the version went into `url`. Each tool's `path` begins with `/`.
- `$EXAMPLE_KEY` became `{key}` in `key.value`. The key itself is in no file.
- The agent chooses `text` and `voice`. `model` and `format` are fixed, so they are written into the body and not into `inputSchema`.
- The answer is a job, so the connector has a `wait` and the tool has `"waits": true`.
- `Idempotency-Key` became `once`: the app makes a new value for each call, and the same value when it sends the call again.
- The sound comes back as an address, so `files.from` names where it is in the finished answer.

## The connector

| Field | |
|---|---|
| `id` | small letters, digits and dashes, beginning with a letter. Tools are named `<id>_<tool>`, so keep it short |
| `name` | what the person reads on the Plugins page |
| `line` | one sentence for the person: what their agents do with it |
| `page` | the service's own website, opened from the page |
| `url` | the address every `path` is added to. `https://`; `http://` only for a service on this computer or its network |
| `key` | `header` (default `Authorization`), `value` with `{key}` in it (default `Bearer {key}`), `says`: which key, in the service's words. Leave `key` out when the service needs none |
| `once` | the header that makes a repeated request count once. Without it, a request that may have been taken is never sent again, and the agent is told so |
| `busy` | answers besides 429 that mean "not now", where the service took nothing: `[503]`. They are asked again after a pause |
| `wait` | how to ask for a job that takes a while (below) |
| `tools` | at least one |

## A tool

| Field | |
|---|---|
| `name` | small letters, digits and `_`, beginning with a letter: `make_picture` |
| `title` | the job as a person names it: "Make a picture from words" |
| `description` | for the agent: what it does, how long it takes, when to use another tool instead. A tool that `spends` gets a sentence about money added |
| `spends` | `true` when a call costs the person money. Required for every method but GET |
| `inputSchema` | JSON Schema, `{ "type": "object", "properties": { … } }`. Before anything is paid for, the app checks `type`, `enum`, `required`, `minimum` and `maximum`, `minLength` and `maxLength`, and `minItems` and `maxItems`, and fills in each `default` |
| `request` | `method` (default GET), `path`, `query`, `headers`, `body` (JSON), `timeout` in seconds (default 60; give a slow job more) |
| `waits` | the answer names a job, asked for with the connector's `wait` |
| `files` | `from`: where the answer has the files; `folder`: where they are saved in the working folder (default `made`) |
| `gives` | the places of the answer the agent gets: `["usage", "request_id"]`. Without it, the agent gets the whole answer, or only the files' paths when there are files |
| `annotations` | MCP's hints, only where the ones made from the method are wrong (GET reads only, DELETE destroys) |

**Gaps.** `"{size}"` as a whole value is the argument with its own type, so a number stays a number. `"Bearer {key}"` is text with the value
in it. A field whose argument was left out is left out of the request. Every argument must be used in the request, and every gap must be an argument.

**A person's files.** `"{picture:data-url}"` sends the file at that path as a data URL, and `"{picture:base64}"` sends its bytes. A path is in
the working folder, or absolute. A list is made item by item: `{ "each": "pictures", "as": { "image_url": "{item:data-url}" } }`.

**Places in an answer:** `data[*].url` (every item), `jobs[0].id`, `error.code`.

**Files that come back** may be addresses, data URLs or base64. Each is saved with the ending its first bytes say. A tool with `files` also
takes `save_as`, a path without the ending. Nothing is overwritten: a second file of that name gets a number.

## Waiting for a job

| Field of `wait` | |
|---|---|
| `id` | the places of the job's name in the first answer. The first that is there counts: `["request_id", "error.request_id"]` |
| `path` | what to ask, with `{id}`: `/jobs/{id}` |
| `done` | what a finished answer says: `{ "status": "completed" }`. A value or a list of values, for each place |
| `failed` | what a failed one says. The service's words go to the agent |
| `still` | an error that only means "still running": `{ "error.code": "task_still_running" }` |
| `every` | seconds between two questions (default 3) |
| `most` | seconds until the app stops asking (default 900) |

The finished answer is what `files` and `gives` read.

