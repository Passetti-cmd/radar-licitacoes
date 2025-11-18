import api from "./axios";

export async function getKeywords(token: string) {
  const res = await api.get("/keywords", {
    headers: { Authorization: `Bearer ${token}` },
  });
  return res.data;
}

export async function createKeyword(token: string, keyword: string) {
  const res = await api.post(
    "/keywords",
    { keyword },
    { headers: { Authorization: `Bearer ${token}` } }
  );
  return res.data;
}

export async function deleteKeyword(token: string, keywordId: number) {
  const res = await api.delete(`/keywords/${keywordId}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return res.data;
}