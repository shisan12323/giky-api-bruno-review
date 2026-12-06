# Giky API media workflow review for Bruno

This Bruno OpenCollection contains two read-only [Giky API](https://gikyapi.com/) requests. Inspect available model metadata before committing a media brief, or check a task UUID you already created in another approved workflow.

[Fetch in Bruno](https://fetch.usebruno.com?url=https%3A%2F%2Fgithub.com%2Fshisan12323%2Fgiky-api-bruno-review.git)

1. Open the repository root in Bruno and choose the `giky` environment.
2. Run **Read public model catalog** without a key. The collection checks the USD currency and model response shape.
3. To check an existing job, set `taskId` to its UUID and enter an authorized API key in Bruno's local secret variable `gikyApiKey`. Run **Review an existing task status**. It checks that the response matches the requested job.

The collection contains only GET requests and won't create a job. Keep any real API key out of saved files, command-line flags, logs, and shared reports. Read the [Giky API docs](https://gikyapi.com/docs/) for status details. Use the catalog prices as published rates and account for separate charges when planning usage.

The native CLI test sends both requests to a loopback fixture. It does not hit Giky's live endpoint.
