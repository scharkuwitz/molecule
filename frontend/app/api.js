// Every backend call uses a relative /api URL, so the same build works on any host.

async function request(path, options) {
  const res = await fetch(`/api${path}`, options);
  if (!res.ok) {
    let message = `Request failed (HTTP ${res.status})`;
    try {
      const body = await res.json();
      if (typeof body.detail === "string") message = body.detail;
    } catch {
      // response was not JSON (e.g. backend down); keep the generic message
    }
    throw new Error(message);
  }
  return res.status === 204 ? null : res.json();
}

export const listGraphs = () => request("/graphs");
export const getGraph = (id) => request(`/graphs/${id}`);
export const deleteGraph = (id) => request(`/graphs/${id}`, { method: "DELETE" });

export function uploadGraph(file) {
  const form = new FormData();
  form.append("file", file);
  return request("/graphs", { method: "POST", body: form });
}
