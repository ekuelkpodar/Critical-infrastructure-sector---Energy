import type { Metadata } from "next";
import { Suspense } from "react";
import { Badge, Callout, Loading } from "@atlas/ui";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { StatExplorer } from "@/components/StatExplorer";

const DESCRIPTION = "National energy statistics: production, consumption by sector, electricity generation and sales, generating capacity, nuclear operations and fuel supply - each a dated observation from EIA or the NRC.";
export const metadata: Metadata = { title: "National Energy Statistics", description: DESCRIPTION };

export default function Page() {
  return (
    <div>
      <PageHeader title="National Energy Statistics" crumbs={crumbsFor("/statistics")} badges={<Badge tone="accent">Public statistics</Badge>} description={DESCRIPTION} />
      <div className="mb-5"><Callout title="What is and is not here">Loaded: EIA Monthly Energy Review (annual since 1949 and recent monthly values), EIA State Energy Data System (annual by state since 2005), the EIA-860M generator inventory aggregated to state and technology, and the NRC daily reactor status report aggregated nationally. Not loaded: hourly grid data (EIA-930), outage event counts (DOE OE-417) and anything below state level. Annual, monthly and daily values are never mixed in one chart.</Callout></div>
      <Suspense fallback={<Loading />}><StatExplorer domains={["production"]} defaultMetric="primary-energy-production" /></Suspense>
    </div>
  );
}
