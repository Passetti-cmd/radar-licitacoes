// frontend/src/api/axios.ts
import axios from "axios";

const api = axios.create({
  baseURL: "http://localhost:8000", 
  // Se for testar em outro IP, mude aqui
  // withCredentials: true, // só se precisar de cookies
});

export default api;
