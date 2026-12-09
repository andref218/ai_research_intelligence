/**
 * Handles communication with the FastAPI backend
 * to execute research requests and retrieve progress events.
 */

const API_URL = import.meta.env.VITE_API_URL;

function parseSSEFrame(frame) {
  let eventName = "message";
  const dataLines = [];

  for (const line of frame.split(/\r?\n/)) {
    if (line.startsWith("event:")) {
      eventName = line.slice(6).trim();
    } else if (line.startsWith("data:")) {
      dataLines.push(line.slice(5).trimStart());
    }
  }

  if (dataLines.length === 0) return null;

  return {
    event: eventName,
    data: JSON.parse(dataLines.join("\n")),
  };
}

export async function executeResearch(objective, requestedFormats, onEvent) {
  const response = await fetch(`${API_URL}/research/stream`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "text/event-stream",
    },
    body: JSON.stringify({
      objective,
      requested_formats: requestedFormats,
    }),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => null);

    throw new Error(
      error?.detail || "An error occurred while executing the research.",
    );
  }

  if (!response.body) {
    throw new Error("The server did not provide a streaming response.");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();

  let buffer = "";

  try {
    while (true) {
      const { value, done } = await reader.read();

      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      buffer = buffer.replace(/\r\n/g, "\n");

      const frames = buffer.split("\n\n");
      buffer = frames.pop();

      for (const frame of frames) {
        const event = parseSSEFrame(frame);

        if (!event) continue;

        if (event.event === "research_completed") {
          return event.data;
        }

        if (event.event === "research_failed") {
          throw new Error(
            event.data?.message ||
              "An error occurred while executing the research.",
          );
        }

        onEvent?.(event);
      }
    }

    buffer += decoder.decode();

    if (buffer.trim()) {
      const event = parseSSEFrame(buffer);

      if (event?.event === "research_completed") {
        return event.data;
      }

      if (event?.event === "research_failed") {
        throw new Error(
          event.data?.message ||
            "An error occurred while executing the research.",
        );
      }

      if (event) onEvent?.(event);
    }

    throw new Error("The research stream ended before completion.");
  } finally {
    reader.releaseLock();
  }
}
