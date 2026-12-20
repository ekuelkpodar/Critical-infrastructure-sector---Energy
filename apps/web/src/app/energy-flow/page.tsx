import type { Metadata } from "next";
import { Suspense } from "react";
import { Badge, Loading } from "@atlas/ui";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { EnergyFlow } from "./EnergyFlow";

const DESCRIPTION = "Where U.S. energy comes from and where it goes: primary energy from each source, through the electric power sector, to homes, businesses, industry and transportation - drawn from the EIA Monthly Energy Review for the year you choose.";
export const metadata: Metadata = { title: "Energy Flow Explorer", description: DESCRIPTION };

export default function Page() {
  return (
    <div>
      <PageHeader title="Energy Flow Explorer" crumbs={crumbsFor("/energy-flow")} badges={<><Badge tone="accent">Public statistics</Badge><Badge>EIA Monthly Energy Review</Badge></>} description={DESCRIPTION} />
      <Suspense fallback={<Loading />}><EnergyFlow /></Suspense>
    </div>
  );
}
