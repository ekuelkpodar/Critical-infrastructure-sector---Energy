// Site identity. Shared by server and client components; the sector number follows the alphabetical CISA list.
export const SITE = { name: "Energy Intelligence Atlas", org: "Applied Insight", tagline: "Understanding, Visualizing and Protecting America's Energy Critical Infrastructure",
  short: "En", sector: "Energy", sectorNumber: 8, sectorCount: 16, sectorLabel: "Sector 08 of 16",
  url: process.env.ATLAS_PUBLIC_URL ?? "http://localhost:3000" };
