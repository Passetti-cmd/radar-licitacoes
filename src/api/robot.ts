// frontend/src/api/robot.ts
import api from "./axios";

export async function runScraper() {
  const res = await api.post("/robot/run-scraper");
  return res.data;
}
