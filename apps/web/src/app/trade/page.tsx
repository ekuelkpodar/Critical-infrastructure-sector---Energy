import type { Metadata } from "next";
import { Suspense } from "react";
import { Badge, Callout, Loading } from "@atlas/ui";
import { MSN_NAMES, SeriesCard } from "@/components/EnergyCharts";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { StatExplorer } from "@/components/StatExplorer";

const DESCRIPTION = "Energy imports and exports by fuel, in common energy units, from the EIA Monthly Energy Review - how U.S. energy supply connects to the world.";
export const metadata: Metadata = { title: "Energy Trade", description: DESCRIPTION };

export default function Page() {
  return (
    <div className="space-y-5">
      <PageHeader title="Energy Trade" crumbs={crumbsFor("/trade")} badges={<Badge tone="accent">Public statistics</Badge>} description={DESCRIPTION} />
      <Callout title="Reading trade in Btu">Imports and exports are shown in quadrillion Btu so that different fuels can be compared on one axis. Net imports (imports minus exports) are not stored as a separate series because they can be negative; compare the two lines instead. Trade by partner country is not loaded.</Callout>
      <div className="grid gap-5 xl:grid-cols-2">
        <SeriesCard title="Total primary energy imports" metric="energy-imports" names={MSN_NAMES} entities={["msn:TEIMBUS"]} />
        <SeriesCard title="Total primary energy exports" metric="energy-exports" names={MSN_NAMES} entities={["msn:TEEXBUS"]} />
        <SeriesCard title="Imports by fuel" metric="energy-imports" names={MSN_NAMES} entities={["msn:COIMBUS", "msn:RQIMBUS", "msn:NGIMBUS", "msn:CLIMBUS"]} />
        <SeriesCard title="Exports by fuel" metric="energy-exports" names={MSN_NAMES} entities={["msn:COEXBUS", "msn:RQEXBUS", "msn:NGEXBUS", "msn:CLEXBUS"]} />
      </div>
      <Suspense fallback={<Loading />}><StatExplorer domains={["trade"]} defaultMetric="energy-imports" /></Suspense>
    </div>
  );
}
