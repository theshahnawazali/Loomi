# Security Policy

Thank you for helping keep Loomi and its users safe.

## Supported versions

Only the latest release receives security fixes.

| Version | Supported |
|---|---|
| Latest release | Yes |
| Older releases | No |

## Reporting a vulnerability

**Please do not report security problems in a public issue, discussion or pull request.**

Report them privately in one of these ways:

1. Use GitHub's **"Report a vulnerability"** button in the **Security** tab of this repository.

Please include:

- a short description of the problem and its impact,
- the steps needed to reproduce it (requests, payloads or a small proof of concept),
- the affected version or commit,
- any suggestion for a fix, if you have one.

## What to expect

| Step | Target time |
|---|---|
| First reply confirming that your report was received | within 7 days |
| Assessment and an update on severity | within 14 days |
| Fix or a mitigation plan for confirmed issues | as soon as possible, depending on severity |

You will be kept informed while the issue is being fixed. Once a fix is released, you are welcome
to disclose the issue publicly, and you will be credited in the changelog if you wish.

## Scope

In scope:

- the Loomi backend (API, Celery worker and the code in this repository),
- authentication and authorization problems, for example accessing another user's projects,
  datasets or models,
- injection, unsafe file handling, and exposure of secrets or user data.

Out of scope:

- problems in third-party services or libraries themselves (report those to their maintainers),
  unless Loomi uses them in an unsafe way,
- denial of service through very high traffic,
- social engineering, and attacks that need physical access to a device.

## Security notes for people who run Loomi

- **Keep secrets out of git.** Store them in a `.env` file that is listed in `.gitignore`.
  If a key was ever committed or shared, rotate it.
- **Never expose the Supabase service role key** to a browser or a frontend. It belongs on the backend only.
- **Use strong, unique values** for `SECRET_KEY` and do not reuse the example values.
- **Keep Storage buckets private.** Datasets and trained models can contain sensitive data.
- **Trained models are serialized with `joblib`, which is based on `pickle`.** Loading a model
  file from an untrusted source can run arbitrary code. Only load model files that were
  produced by your own Loomi instance.
- **Keep dependencies up to date**, especially FastAPI, scikit-learn and the Supabase client.

## Safe harbor

If you make a good-faith effort to follow this policy (no data destruction, no access to other
people's data beyond what is needed to demonstrate the issue, and private disclosure), we will
not take legal action against you for your research.