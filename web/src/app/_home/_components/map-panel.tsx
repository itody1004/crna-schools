"use client";

import dynamic from "next/dynamic";

import type { SchoolMapPoint } from "./us-school-map";

const UsSchoolMap = dynamic(() => import("./us-school-map"), { ssr: false });

export default function SchoolMapPanel({ points }: { points: SchoolMapPoint[] }) {
  return <UsSchoolMap points={points} />;
}
