/**
 * Handles communication with the FastAPI backend
 * to execute research requests and retrieve the results.
 */

const API_URL = import.meta.env.VITE_API_URL;

export async function executeResearch(objective, requestedFormats) {
  const response = await fetch(`${API_URL}/research`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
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

  return response.json();
}
