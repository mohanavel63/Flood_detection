import { MapContainer, TileLayer } from "react-leaflet";

export default function App() {
  return (
    <div className="app">
      <div className="sidebar">
        <h2>🌊 Flood Risk Dashboard</h2>

        <select>
          <option>Select District</option>
        </select>

        <select>
          <option>Select Area</option>
        </select>

        <button>Predict Flood Risk</button>
      </div>

      <MapContainer center={[11, 78]} zoom={7} className="map">
        <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
      </MapContainer>
    </div>
  );
}
