// For tests and the local preview only: forgets everything when it stops.
export function memoryStore(m = new Map()) { return { get: async (k) => structuredClone(m.get(k)) ?? null, put: async (k, v) => void m.set(k, structuredClone(v)), delete: async (k) => void m.delete(k), list: async (p) => [...m].filter(([k]) => k.startsWith(p)).map(([, v]) => structuredClone(v)) }; }
