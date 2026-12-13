
import API from "./api";

export const getAlerts = async () => {
  const response = await API.get("/api/alerts/");
  return response.data;
};
