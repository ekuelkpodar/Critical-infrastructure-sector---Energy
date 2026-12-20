import Link from "next/link";
import { Card, CardTitle } from "@atlas/ui";
import { BarChart, LineChart } from "./charts";
import { getObs, sourceLine, toSeries } from "@/lib/series";

/**
 * Server-rendered chart cards for EIA series. Each card draws ONE metric from ONE dataset at ONE frequency,
 * so units, programs and periods are never mixed. Missing values stay null (gaps), never zero.
 */
type SeriesSpec = {
  title: string; sub?: string; metric: string; entities: string[]; names?: Record<string, string>; dataset?: string;
  periodType?: "year" | "month" | "day"; from?: string; area?: boolean; zeroBased?: boolean; action?: { href: string; label: string }; height?: number;
};

export async function SeriesCard({ title, sub, metric, entities, names, dataset = "eia-mer-national", periodType = "year", from, area, zeroBased = true, action, height }: SeriesSpec) {
  const qs = new URLSearchParams({ metric, region: "US", dataset, period_type: periodType, entities: entities.join(","), limit: "20000" });
  if (from) qs.set("period_from", from);
  const res = await getObs(qs.toString()).catch(() => null);
  const rows = res?.rows ?? [];
  const series = toSeries(rows, "entity_key", names, entities);
  const unit = rows[0]?.unit;
  return (
    <Card>
      <CardTitle sub={sub ?? (unit ? `United States, ${periodType === "year" ? "annual" : periodType === "month" ? "monthly" : "daily"}, ${unit}` : undefined)}
        action={action ? <Link className="link text-sm" href={action.href}>{action.label}</Link> : undefined}>{title}</CardTitle>
      {series.length === 0
        ? <p className="py-8 text-center text-sm text-muted">No observations are loaded for this series. Nothing is estimated in its place.</p>
        : <LineChart title={title} unit={unit} area={area} zeroBased={zeroBased} height={height} series={series} source={sourceLine(res?.provenance[dataset])} />}
    </Card>
  );
}

/** Latest-snapshot breakdown (e.g. EIA-860M capacity by technology) as a horizontal bar chart, sorted by value. */
export async function BreakdownCard({ title, sub, metric, dataset, exclude = [], include, names, action }: {
  title: string; sub?: string; metric: string; dataset: string; exclude?: string[]; include?: string[]; names?: Record<string, string>; action?: { href: string; label: string };
}) {
  const res = await getObs(new URLSearchParams({ metric, region: "US", dataset, limit: "2000" }).toString()).catch(() => null);
  const rows = res?.rows ?? [];
  const latest = rows.reduce((m, r) => (r.period > m ? r.period : m), "");
  const shown = rows.filter((r) => r.period === latest && !exclude.includes(r.entity_key) && (!include || include.includes(r.entity_key)) && r.value != null).sort((a, b) => (b.value ?? 0) - (a.value ?? 0));
  const unit = shown[0]?.unit;
  return (
    <Card>
      <CardTitle sub={sub ?? (latest ? `United States, as of ${latest}, ${unit}` : undefined)} action={action ? <Link className="link text-sm" href={action.href}>{action.label}</Link> : undefined}>{title}</CardTitle>
      {shown.length === 0
        ? <p className="py-8 text-center text-sm text-muted">No observations are loaded for this breakdown.</p>
        : <BarChart title={title} unit={unit} horizontal categories={shown.map((r) => names?.[r.entity_key] ?? r.entity_label ?? r.entity_key)}
            series={[{ name: latest, data: shown.map((r) => r.value) }]} source={sourceLine(res?.provenance[dataset])} />}
    </Card>
  );
}

/** Short display names for common EIA Monthly Energy Review series. */
export const MSN_NAMES: Record<string, string> = {
  "msn:CLPRBUS": "Coal", "msn:NGPRBUS": "Natural gas (dry)", "msn:PAPRBUS": "Crude oil", "msn:NLPRBUS": "Natural gas plant liquids",
  "msn:NUETBUS": "Nuclear", "msn:REPRBUS": "Renewables", "msn:TEPRBUS": "Total production", "msn:TETCBUS": "Total consumption",
  "msn:CLETPUS": "Coal", "msn:NGETPUS": "Natural gas", "msn:NUETPUS": "Nuclear", "msn:HVETPUS": "Hydroelectric", "msn:WYETPUS": "Wind",
  "msn:SOETPUS": "Solar", "msn:PAETPUS": "Petroleum", "msn:GEETPUS": "Geothermal", "msn:WDETPUS": "Wood", "msn:WSETPUS": "Waste", "msn:ELETPUS": "Total",
  "msn:ESRCUUS": "Residential", "msn:ESCMUUS": "Commercial", "msn:ESICUUS": "Industrial", "msn:ESTCUUS": "All sectors",
  "msn:CKTCEUS": "Coal", "msn:NNTCEUS": "Natural gas", "msn:PMTCEUS": "Petroleum", "msn:TETCEUS": "Total",
  "msn:TEIMBUS": "Imports", "msn:TEEXBUS": "Exports", "msn:COIMBUS": "Crude oil imports", "msn:COEXBUS": "Crude oil exports",
  "msn:NGIMBUS": "Natural gas imports", "msn:NGEXBUS": "Natural gas exports", "msn:PMIMBUS": "Petroleum imports", "msn:PMEXBUS": "Petroleum exports",
  "msn:CLIMBUS": "Coal imports", "msn:CLEXBUS": "Coal exports", "msn:RQIMBUS": "Petroleum products imports", "msn:RQEXBUS": "Petroleum products exports",
  "msn:HVTCBUS": "Hydroelectric", "msn:WYTCBUS": "Wind", "msn:SOTCBUS": "Solar", "msn:GETCBUS": "Geothermal", "msn:BMTCBUS": "Biomass",
  "msn:BFTCBUS": "Biofuels", "msn:WDTCBUS": "Wood", "msn:WSTCBUS": "Waste", "msn:RETCBUS": "Total renewable",
  "msn:CODPUUS": "Domestic first purchase", "msn:RACPUUS": "Refiner acquisition cost (composite)", "msn:COIMUUS": "Landed cost of imports",
  "msn:RUUCUUS": "Regular gasoline", "msn:MGUCUUS": "Gasoline, all grades", "msn:DFONUUS": "On-highway diesel",
  "msn:NGCGUUS": "Citygate", "msn:NGRCUUS": "Residential", "msn:NGCCUUS": "Commercial", "msn:NGINUUS": "Industrial", "msn:NGEIUUS": "Electric power",
  "msn:PAPRPUS": "Crude oil production", "msn:PATCPUS": "Products supplied", "msn:PAIMPUS": "Imports", "msn:PAEXPUS": "Exports", "msn:NLPRPUS": "NGL production",
  "msn:NGMPPUS": "Marketed production", "msn:NGPRPUS": "Dry production", "msn:NGTCPUS": "Consumption", "msn:NGIMPUS": "Imports", "msn:NGEXPUS": "Exports",
  "msn:CLPRPUS": "Production", "msn:CLTCPUS": "Consumption", "msn:CLIMPUS": "Imports", "msn:CLEXPUS": "Exports",
  "msn:ESRCPUS": "Residential", "msn:ESCCPUS": "Commercial", "msn:ESICPUS": "Industrial", "msn:ESACPUS": "Transportation", "msn:ESTCPUS": "Total retail sales",
};

/** Display names for EIA-860M technology groups. */
export const TECH_NAMES: Record<string, string> = {
  "tech:natural-gas": "Natural gas", "tech:coal": "Coal", "tech:nuclear": "Nuclear", "tech:wind": "Wind", "tech:solar": "Solar", "tech:hydro": "Hydroelectric",
  "tech:battery-storage": "Battery storage", "tech:pumped-storage": "Pumped storage", "tech:petroleum": "Petroleum", "tech:biomass": "Biomass",
  "tech:geothermal": "Geothermal", "tech:other-storage": "Other storage", "tech:other": "Other", "tech:all": "All technologies",
};
