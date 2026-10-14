"use client";

import { useEffect, useState } from "react";

import { useRouter } from "next/navigation";

import { LatLngBounds } from "leaflet";
import { CircleMarker, MapContainer, TileLayer, Tooltip, useMap } from "react-leaflet";

type Status = "active" | "closing" | "inactive";

export type SchoolMapPoint = {
  id: string;
  name: string;
  city: string;
  state: string;
  lat: number;
  lng: number;
  status: Status;
};

type Props = {
  points: SchoolMapPoint[];
};

const STATUS_COLOR: Record<Status, string> = {
  active: "#246b73",
  closing: "#b4472f",
  inactive: "#8a8a8a",
};

const STATUS_LABEL: Record<Status, string> = {
  active: "Active",
  closing: "Closing",
  inactive: "Inactive",
};

function FitToPoints({ points }: Props) {
  const map = useMap();

  useEffect(() => {
    if (points.length === 0) {
      map.setView([39.5, -98.35], 4, { animate: false });
      return;
    }

    if (points.length === 1) {
      map.setView([points[0].lat, points[0].lng], 8, { animate: false });
      return;
    }

    const bounds = new LatLngBounds(points.map((point) => [point.lat, point.lng] as [number, number]));
    map.fitBounds(bounds.pad(0.18), { animate: false });
  }, [map, points]);

  return null;
}

export default function UsSchoolMap({ points }: Props) {
  const router = useRouter();
  const [hoveredPointId, setHoveredPointId] = useState<string | null>(null);

  return (
    <MapContainer
      center={[39.5, -98.35]}
      className="us-school-map"
      preferCanvas
      scrollWheelZoom
      style={{ height: "100%", width: "100%" }}
      zoom={4}
    >
      <FitToPoints points={points} />
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      {points.map((point) => (
        <CircleMarker
          className="school-marker"
          key={point.id}
          center={[point.lat, point.lng]}
          eventHandlers={{
            click: () => {
              router.push(`/schools/${point.id}`);
            },
            mouseout: () => {
              setHoveredPointId((current) => (current === point.id ? null : current));
            },
            mouseover: () => {
              setHoveredPointId(point.id);
            },
          }}
          fillColor={STATUS_COLOR[point.status]}
          fillOpacity={0.88}
          opacity={0.9}
          radius={hoveredPointId === point.id ? 6 : 4}
          stroke
          weight={1}
        >
          <Tooltip direction="top" offset={[0, -8]} opacity={1}>
            <div>
              <strong>{point.name}</strong>
              <div>
                {point.city}, {point.state}
              </div>
              <div>{STATUS_LABEL[point.status]}</div>
              <div className="map-tooltip-action">Click to open detail</div>
            </div>
          </Tooltip>
        </CircleMarker>
      ))}
    </MapContainer>
  );
}
