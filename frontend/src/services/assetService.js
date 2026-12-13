
import API from "./api";

export const getAssets = async () => {
  const response = await API.get("/api/assets/");
  return response.data;
};

export const getAssetPredictions = async (assetId) => {
  const response = await API.get(
    `/api/assets/${assetId}/predictions`
  );
  return response.data;
};
