import { useEffect, useState } from "react";
import {
  Circle,
  MapContainer,
  TileLayer,
  Marker,
  Popup,
  useMap
} from "react-leaflet";

import api from "../../api/axios";
import "./MapGeo.css";
import "leaflet/dist/leaflet.css";

const DEFAULT_CENTER = [27.7172, 85.324];
const SEARCH_CONTEXTS = {
  city: {
    label: "City",
    radiusKm: 5
  },
  remote: {
    label: "Remote",
    radiusKm: 15
  }
};

function ChangeMapView({ center }) {
  const map = useMap();

  useEffect(() => {
    if (center) {
      map.setView(center, 15);
    }
  }, [center, map]);

  return null;
}

function cssVar(name, fallback) {
  if (typeof window === "undefined") {
    return fallback;
  }
  const value = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  return value || fallback;
}

export default function MapGeo() {
  const [userLocation, setUserLocation] = useState(null);
  const [nearbyFriends, setNearbyFriends] = useState([]);
  const [searchContext, setSearchContext] = useState("city");
  const [nearbyRadiusKm, setNearbyRadiusKm] = useState(SEARCH_CONTEXTS.city.radiusKm);
  const [nearbyStatus, setNearbyStatus] = useState("");
  const [locationError, setLocationError] = useState(() => {
    if (typeof navigator === "undefined" || !navigator.geolocation) {
      return "Geolocation is not supported by this browser.";
    }

    return "";
  });

  useEffect(() => {
    if (typeof navigator === "undefined" || !navigator.geolocation) {
      return;
    }

    navigator.geolocation.getCurrentPosition(
      (position) => {
        setUserLocation([
          position.coords.latitude,
          position.coords.longitude
        ]);
        setLocationError("");
      },
      (error) => {
        setLocationError(error.message || "Unable to get your location.");
      },
      {
        enableHighAccuracy: true,
        timeout: 10000,
        maximumAge: 0
      }
    );
  }, []);
  

  useEffect(() => {
    if (!userLocation) {
      return;
    }

    let ignore = false;

    async function syncNearbyFriends() {
      setNearbyStatus("Finding nearby friends...");

      try {
        const [latitude, longitude] = userLocation;

        await api.post("/location/update/", {
          latitude,
          longitude,
          is_sharing: true
        });

        const response = await api.get("/users/nearby/", {
          params: {
            context: searchContext
          }
        });

        if (ignore) {
          return;
        }

        setNearbyFriends(response.data.results || []);
        setNearbyRadiusKm(response.data.radius_km || SEARCH_CONTEXTS[searchContext].radiusKm);
        setNearbyStatus("");
      } catch (error) {
        if (ignore) {
          return;
        }

        const message =
          error.response?.data?.detail ||
          "Log in to share your location and find nearby friends.";

        setNearbyFriends([]);
        setNearbyRadiusKm(SEARCH_CONTEXTS[searchContext].radiusKm);
        setNearbyStatus(message);
      }
    }

    syncNearbyFriends();

    return () => {
      ignore = true;
    };
  }, [userLocation, searchContext]);

  const mapCenter = userLocation || DEFAULT_CENTER;
  const radiusMeters = nearbyRadiusKm * 1000;
  const circleColor = cssVar("--primary", "#0a84ff");
  const circleFillColor = cssVar("--primary", "#0a84ff");

  return (
    <div className="map-geo">
      <div className="map-geo__context-switcher">
        {Object.entries(SEARCH_CONTEXTS).map(([value, context]) => (
          <button
            key={value}
            type="button"
            className={`map-geo__context-button ${searchContext === value ? "map-geo__context-button--active" : ""}`}
            onClick={() => setSearchContext(value)}
          >
            {context.label}
          </button>
        ))}
      </div>

      {locationError && (
        <div className="map-geo__notice map-geo__notice--error">
          {locationError}
        </div>
      )}

      {nearbyStatus && !locationError && (
        <div className="map-geo__notice map-geo__notice--status">
          {nearbyStatus}
        </div>
      )}

      <MapContainer center={mapCenter} zoom={userLocation ? 15 : 13} className="map-geo__map">
        <ChangeMapView center={userLocation} />

        <TileLayer
          attribution='&copy; OpenStreetMap contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />

        {userLocation && (
          <>
            <Circle
              center={userLocation}
              radius={radiusMeters}
              pathOptions={{
                color: circleColor,
                fillColor: circleFillColor,
                fillOpacity: 0.12,
                weight: 2
              }}
            />

            <Marker position={userLocation}>
              <Popup>
                <strong>Your current location</strong>
                <br />
                Nearby radius: {nearbyRadiusKm}km
              </Popup>
            </Marker>
          </>
        )}

        {nearbyFriends.map((friend) => (
          <Marker key={friend.user_id} position={[friend.latitude, friend.longitude]}>
            <Popup>
              <strong>{friend.username}</strong>
              <br />
              {friend.distance_km}km away
              <br />
              Last updated: {new Date(friend.updated_at).toLocaleString()}
            </Popup>
          </Marker>
        ))}
      </MapContainer>
    </div>
  );
}
