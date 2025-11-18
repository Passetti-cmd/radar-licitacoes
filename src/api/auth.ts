// frontend/src/api/auth.ts
import api from "./axios";

export async function login(email: string, password: string) {
  // API do FastAPI está usando OAuth2PasswordRequestForm, então enviamos como form data
  const params = new URLSearchParams();
  params.append("username", email);
  params.append("password", password);

  const response = await api.post("/auth/login", params, {
    headers: {
      "Content-Type": "application/x-www-form-urlencoded",
    },
  });

  return response.data; // { access_token: "...", token_type: "bearer" }
}
