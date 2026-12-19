import Link from "next/link";
import type { Metadata } from "next";
import type { Kpi } from "@atlas/types";
import { Badge, Callout, Card, CardTitle, NotAvailableCard, SourceList, StatCard, formatValue } from "@atlas/ui";
import { BreakdownCard, MSN_NAMES, SeriesCard, TECH_NAMES } from "@/components/EnergyCharts";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { Tour } from "@/components/Tour";
import { api } from "@/lib/api";

export const metadata: Metadata = { title: "National Energy Overview", description: "Executive dashboard for the U.S. energy sector: production, consumption, electricity, capacity, nuclear, storage, prices, employment and emissions, each with its source." };


export default async function Overview() {
  const o = await api<{ sector: any; kpis: Kpi[]; kpi_groups: string[]; not_available: { label: string; reason: string }[]; coverage: any; datasets: any[] }>("/overview");
  const groups = o.kpi_groups?.length ? o.kpi_groups : Array.from(new Set(o.kpis.map((k) => k.group)));

  return (
    <div className="space-y-6">
      <PageHeader title="National Energy Overview" crumbs={crumbsFor("/overview")}
        description={<>The U.S. energy sector at a glance. Every figure is a dated observation from a named public source; open <em>Definition and source</em> on any card to see how it was measured and what it does not cover.</>}
        badges={<><Badge tone="accent">Public statistics</Badge><Badge>{o.coverage.observations.toLocaleString()} observations · {o.coverage.first_year}–{o.coverage.last_year}</Badge><Badge>{o.coverage.datasets_loaded} of {o.coverage.datasets_registered} registered datasets loaded</Badge></>} />
      <Tour />

      <Card id="tour-sector">
        <div className="grid gap-4 lg:grid-cols-[1fr_auto]">
          <div>
            <h2 className="text-base font-semibold">What is the Energy Sector?</h2>
            <p className="mt-1 max-w-[80ch] text-[0.95rem]">{o.sector.description}</p>
            <p className="mt-2 text-sm text-muted">Sector Risk Management Agency: {o.sector.srma}</p>
          </div>
          <dl className="grid grid-cols-3 gap-4 self-start text-center lg:w-80">
            {[[o.coverage.segments_profiled, "subsectors profiled"], [o.coverage.industry_categories, "NAICS industries"], [16, "infrastructure sectors"]].map(([v, l]) => (
              <div key={l as string} className="rounded-md bg-surface-2 px-2 py-3"><dd className="num text-xl font-semibold">{v}</dd><dt className="text-xs text-muted">{l}</dt></div>
            ))}
          </dl>
        </div>
      </Card>

      {groups.map((g, i) => {
        const ks = o.kpis.filter((k) => k.group === g);
        if (!ks.length) return null;
        return (
          <section key={g} aria-labelledby={`g-${i}`} id={i === 0 ? "tour-kpis" : undefined}>
            <h2 id={`g-${i}`} className="mb-2 text-lg font-semibold">{g}</h2>
            <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">{ks.map((k) => <StatCard key={k.id} kpi={k} />)}</div>
          </section>
        );
      })}

      <Callout title="Where the energy goes">
        Follow primary energy from each source through the electric power sector to homes, businesses, industry and transportation in the <Link className="link" href="/energy-flow">Energy Flow Explorer</Link>. It is drawn directly from the Monthly Energy Review consumption tables for the year you choose.
      </Callout>

      <div className="grid gap-5 xl:grid-cols-2" id="tour-charts">
        <SeriesCard title="Primary energy production by source" metric="primary-energy-production" names={MSN_NAMES}
          entities={["msn:NGPRBUS", "msn:PAPRBUS", "msn:CLPRBUS", "msn:NLPRBUS", "msn:NUETBUS", "msn:REPRBUS"]} action={{ href: "/statistics?metric=primary-energy-production", label: "Explore" }} />
        <SeriesCard title="Electricity net generation by source" metric="electricity-net-generation" names={MSN_NAMES} from="1990"
          entities={["msn:NGETPUS", "msn:CLETPUS", "msn:NUETPUS", "msn:WYETPUS", "msn:HVETPUS", "msn:SOETPUS"]} action={{ href: "/segments/electricity", label: "Electricity" }} />
        <BreakdownCard title="Operating generating capacity by technology" metric="operating-generating-capacity" dataset="eia-860m-capacity" exclude={["tech:all"]} names={TECH_NAMES}
          action={{ href: "/atlas?metric=operating-generating-capacity", label: "By state" }} />
        <SeriesCard title="Average retail electricity price by sector" metric="electricity-retail-price" names={MSN_NAMES} from="1990" zeroBased={false}
          entities={["msn:ESRCUUS", "msn:ESCMUUS", "msn:ESICUUS", "msn:ESTCUUS"]} sub="Nominal cents per kilowatthour, annual average, not adjusted for inflation" action={{ href: "/economy", label: "Energy economics" }} />
        <SeriesCard title="Energy imports and exports" metric="energy-imports" names={MSN_NAMES} entities={["msn:TEIMBUS"]} sub="Total primary energy imports, quadrillion Btu (exports are on the Trade page)" action={{ href: "/trade", label: "Energy trade" }} />
        <SeriesCard title="Energy-related CO2 emissions by fuel" metric="energy-co2-emissions" names={MSN_NAMES} from="1973"
          entities={["msn:PMTCEUS", "msn:NNTCEUS", "msn:CKTCEUS"]} action={{ href: "/environment", label: "Emissions" }} />
      </div>

      <section aria-labelledby="na">
        <h2 id="na" className="mb-1 text-lg font-semibold">Not yet available</h2>
        <p className="mb-3 text-sm text-muted">These indicators are part of the dashboard design but have no verified data loaded. They are shown as missing, never as zero.</p>
        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">{o.not_available.map((n) => <NotAvailableCard key={n.label} label={n.label} reason={n.reason} />)}</div>
      </section>

      <Card>
        <CardTitle sub="Which datasets feed this dashboard" action={<Link className="link text-sm" href="/data">Data and methodology</Link>}>Data coverage</CardTitle>
        <ul className="grid grid-cols-1 gap-x-6 gap-y-1.5 text-sm sm:grid-cols-2">
          {o.datasets.map((d) => (
            <li key={d.slug} className="flex min-w-0 flex-wrap items-baseline justify-between gap-x-3 gap-y-1 border-b border-line/60 py-1">
              <span className="min-w-0 truncate">{d.name}</span>
              {d.loaded ? <Badge tone="positive">{formatValue(d.row_count, undefined, { compact: false })} rows · {d.retrieved_at}</Badge> : <Badge tone="caution">Not loaded</Badge>}
            </li>
          ))}
        </ul>
        <div className="mt-4"><SourceList sources={o.sector.sources} title="Sector definition sources" /></div>
      </Card>
    </div>
  );
}
