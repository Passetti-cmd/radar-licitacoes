// frontend/src/api/axios.ts
import axios from "axios";

// API base URL - configure via REACT_APP_API_BASE_URL environment variable
// For Create React App, use REACT_APP_ prefix
// Create .env file in frontend/ with: REACT_APP_API_BASE_URL=http://localhost:8000
const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: API_BASE_URL,
});

export default api;
