import type { Metadata } from "next";
import { Suspense } from "react";
import { Badge, Callout, Loading } from "@atlas/ui";
import { MSN_NAMES, SeriesCard } from "@/components/EnergyCharts";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { StatExplorer } from "@/components/StatExplorer";

const DESCRIPTION = "Energy economics: prices for crude oil, fuels, natural gas and electricity, national energy expenditures, energy intensity, producer prices, employment and establishments in energy industries.";
export const metadata: Metadata = { title: "Energy Economics", description: DESCRIPTION };

export default function Page() {
  return (
    <div className="space-y-5">
      <PageHeader title="Energy Economics" crumbs={crumbsFor("/economy")} badges={<Badge tone="accent">Public statistics</Badge>} description={DESCRIPTION} />
      <Callout title="Nominal prices and separate programs">Prices are nominal (not adjusted for inflation) unless the indicator says otherwise. Employment comes from two programs that measure differently - County Business Patterns (mid-March, annual) and Current Employment Statistics (monthly estimate) - and the Atlas never splices them. County Business Patterns excludes most government-owned utilities.</Callout>
      <div className="grid gap-5 xl:grid-cols-2">
        <SeriesCard title="Crude oil prices" metric="crude-oil-price" names={MSN_NAMES} from="1974" zeroBased={false} entities={["msn:RACPUUS", "msn:CODPUUS"]} sub="Nominal dollars per barrel, annual average" />
        <SeriesCard title="Natural gas prices" metric="natural-gas-price" names={MSN_NAMES} from="1990" zeroBased={false} entities={["msn:NGCGUUS", "msn:NGRCUUS", "msn:NGINUUS", "msn:NGEIUUS"]} sub="Nominal dollars per thousand cubic feet, annual average" />
        <SeriesCard title="Energy expenditures as a share of GDP" metric="energy-expenditures-share-gdp" names={{ "msn:TEGDSUS": "Share of GDP" }} entities={["msn:TEGDSUS"]} />
        <SeriesCard title="Energy use per real dollar of GDP" metric="energy-intensity-gdp" names={{ "msn:TETGRUS": "Energy intensity" }} entities={["msn:TETGRUS"]} />
      </div>
      <Suspense fallback={<Loading />}><StatExplorer domains={["economic"]} defaultMetric="electricity-retail-price" /></Suspense>
    </div>
  );
}
