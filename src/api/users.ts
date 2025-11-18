
import api from "./axios";

export async function getUserProfile(token: string) {
  const res = await api.get("/users/me", {
    headers: { Authorization: `Bearer ${token}` },
  });
  return res.data;
}

export async function updateUserProfile(token: string, data: { name: string; email: string }) {
  const res = await api.put("/users/me", data, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return res.data;
}
