// frontend/src/api/matches.ts
import api from "./axios";

export async function getMatches(token: string, limit: number = 50, offset: number = 0) {
  const res = await api.get("/matches", {
    params: { limit, offset },
    headers: { Authorization: `Bearer ${token}` },
  });
  return res.data;
}
