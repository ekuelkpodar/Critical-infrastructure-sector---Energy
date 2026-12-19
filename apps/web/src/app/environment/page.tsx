import type { Metadata } from "next";
import Link from "next/link";
import { Suspense } from "react";
import type { Kpi } from "@atlas/types";
import { Badge, Callout, Loading, StatCard } from "@atlas/ui";
import { MSN_NAMES, SeriesCard } from "@/components/EnergyCharts";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { StatExplorer } from "@/components/StatExplorer";
import { api } from "@/lib/api";

const DESCRIPTION = "Energy-related carbon dioxide emissions by fuel and the growth of renewable energy, from the EIA Monthly Energy Review - context for the energy transition, not a ranking of any facility, company or community.";
export const metadata: Metadata = { title: "Emissions and Environment", description: DESCRIPTION };

export default async function Page() {
  const o = await api<{ kpis: Kpi[] }>("/overview").catch(() => ({ kpis: [] as Kpi[] }));
  const kpis = o.kpis.filter((k) => k.group === "Environment");
  return (
    <div className="space-y-6">
      <PageHeader title="Emissions and Environment" crumbs={crumbsFor("/environment")} badges={<><Badge tone="accent">EIA Monthly Energy Review</Badge><Badge>National totals</Badge></>} description={DESCRIPTION} />
      <Callout title="Scope of these figures">EIA energy-related CO2 covers carbon dioxide from burning fossil fuels for energy, by fuel. It excludes other greenhouse gases (such as methane leaks from oil and gas systems), non-energy CO2 and emissions from land use. Facility-level emissions (EPA Greenhouse Gas Reporting Program) are deliberately not loaded: the Atlas publishes nothing finer than state level.</Callout>
      {kpis.length > 0 && <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">{kpis.map((k) => <StatCard key={k.id} kpi={k} />)}</div>}
      <div className="grid gap-5 xl:grid-cols-2">
        <SeriesCard title="Energy-related CO2 emissions by fuel" metric="energy-co2-emissions" names={MSN_NAMES} from="1973" entities={["msn:PMTCEUS", "msn:NNTCEUS", "msn:CKTCEUS", "msn:TETCEUS"]} />
        <SeriesCard title="Renewable energy consumption by source" metric="renewable-energy" names={MSN_NAMES} entities={["msn:HVTCBUS", "msn:WYTCBUS", "msn:SOTCBUS", "msn:BMTCBUS", "msn:GETCBUS"]} action={{ href: "/segments/renewable-energy", label: "Renewable energy" }} />
        <SeriesCard title="Electricity from zero-carbon sources" metric="electricity-net-generation" names={MSN_NAMES} from="1990" entities={["msn:NUETPUS", "msn:HVETPUS", "msn:WYETPUS", "msn:SOETPUS"]} sub="Net generation, million kilowatthours. Nuclear, hydro, wind and solar emit no CO2 when generating." />
        <SeriesCard title="Energy use per real dollar of GDP" metric="energy-intensity-gdp" names={{ "msn:TETGRUS": "Energy intensity" }} entities={["msn:TETGRUS"]} />
      </div>
      <Suspense fallback={<Loading />}><StatExplorer domains={["environmental"]} defaultMetric="energy-co2-emissions" /></Suspense>
      <Callout title="Related">Grid, pipeline and generation sustainability practices are described in each <Link className="link" href="/facilities">facility type</Link> and <Link className="link" href="/segments/renewable-energy">subsector</Link> profile.</Callout>
    </div>
  );
}
