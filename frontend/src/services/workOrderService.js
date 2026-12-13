
import API from "./api";

export const getWorkOrders = async () => {
  const response = await API.get("/api/work-orders/");
  return response.data;
};
