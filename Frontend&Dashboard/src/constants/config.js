export const API_BASE_URL = (process.env.REACT_APP_API_BASE_URL ?? "http://127.0.0.1:8000").replace(/\/+$/, "");
export const POLLING_INTERVAL = 2000;
export const AMBULANCE_ID = "AMB001";
export const ETA_RED_THRESHOLD = 30;
export const ETA_YELLOW_THRESHOLD = 60;
export const CONGESTION_THRESHOLD = 7;

export const MAP_CONFIG = {
  center: [13.0827, 80.2707],
  zoom: 13,
};

export const AMBULANCE_POSITION = {
  lat: 13.0150,
  lon: 80.2100,
};

export const JUNCTIONS = {
  J1: { id: "J1", name: "Guindy", coords: [13.0067, 80.2206] },
  J2: { id: "J2", name: "Kathipara", coords: [13.0108, 80.2037] },
  J3: { id: "J3", name: "Teynampet", coords: [13.0418, 80.2472] },
  J4: { id: "J4", name: "Demo", coords: [13.1200, 80.2100] },
};

export const INITIAL_AMBULANCE_DATA = {
  ambulance_id: AMBULANCE_ID,
  emergency_mode: true,
  latitude: AMBULANCE_POSITION.lat,
  longitude: AMBULANCE_POSITION.lon,
  speed_kmph: 45,
  route: ["J2", "J3"],
};
