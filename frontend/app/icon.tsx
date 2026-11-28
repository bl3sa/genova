import { ImageResponse } from "next/og";

export const size = { width: 64, height: 64 };
export const contentType = "image/png";

export default function Icon() {
  return new ImageResponse(
    <div style={{
      display: "flex", alignItems: "center", justifyContent: "center", width: "100%", height: "100%",
      borderRadius: 15, background: "#241d3d", color: "#cebdff", fontSize: 42, fontWeight: 700,
    }}>
      G
    </div>,
    size,
  );
}
