import type { Metadata } from "next";
import { Suspense } from "react";
import { Badge, Loading } from "@atlas/ui";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { AtlasExplorer } from "./AtlasExplorer";

export const metadata: Metadata = { title: "Geographic Atlas", description: "State-level maps of energy consumption, production, prices, expenditures, generating capacity and energy industry statistics, with suppression respected." };

export default function Page() {
  return (
    <div>
      <PageHeader title="Geographic Atlas" crumbs={crumbsFor("/atlas")} badges={<><Badge tone="accent">State level only</Badge><Badge>Aggregated public statistics</Badge></>}
        description="How energy is produced, consumed, priced and generated, state by state. The Atlas maps aggregated statistics only: there are no plant, substation, pipeline or other facility locations, and no security information, on this map." />
      <Suspense fallback={<Loading label="Loading map" />}><AtlasExplorer /></Suspense>
    </div>
  );
}
