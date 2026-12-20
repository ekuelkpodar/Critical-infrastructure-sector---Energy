"use client";
import { useMemo } from "react";
import Link from "next/link";
import { Badge, Callout, Card, CardTitle, ErrorState, Loading, Select, formatValue } from "@atlas/ui";
import { SankeyChart, type SankeyLink, type SankeyNode } from "@/components/charts";
import { useApi } from "@/lib/client";
import { useUrlState } from "@/lib/urlstate";

type Flow = {
  year: string; unit: string; years: string[]; nodes: { key: string; label: string; layer: number }[];
  links: { source: string; target: string; value: number; msn: string; label: string }[]; totals: Record<string, number>; missing: string[];
  provenance: any; method: string; note: string;
};
// Fixed colour slot per node so a node keeps its colour across years.
const SLOT: Record<string, number> = { coal: 7, "natural-gas": 0, petroleum: 3, nuclear: 4, hydro: 1, wind: 5, solar: 2, geothermal: 6, biomass: 2,
  "electric-power": 4, residential: 1, commercial: 5, industrial: 0, transportation: 3, losses: 7 };
const THRESHOLDS = [["0", "Show every series"], ["10", "Hide links under 10 trillion Btu"], ["100", "Hide links under 100 trillion Btu"], ["500", "Hide links under 500 trillion Btu"]];

export function EnergyFlow() {
  const [s, set] = useUrlState({ year: "", min: "10" });
  const flow = useApi<Flow>(`/energy/flow?min_value=${encodeURIComponent(s.min || "10")}${s.year ? `&year=${s.year}` : ""}`);
  const d = flow.data;
  const { nodes, links } = useMemo(() => {
    if (!d) return { nodes: [] as SankeyNode[], links: [] as SankeyLink[] };
    const label = Object.fromEntries(d.nodes.map((n) => [n.key, n.label]));
    return {
      nodes: d.nodes.map((n) => ({ name: n.key, label: n.label, depth: n.layer, slot: SLOT[n.key] ?? 0 })),
      links: d.links.map((l) => ({ source: l.source, target: l.target, value: l.value, sourceLabel: label[l.source], targetLabel: label[l.target],
        label: `${formatValue(l.value, d.unit)} · ${l.label} (MER series ${l.msn})` })),
    };
  }, [d]);

  if (flow.loading && !d) return <Loading label="Loading energy flows" />;
  if (flow.error) return <ErrorState message={flow.error} onRetry={flow.reload} />;
  if (!d) return null;
  const src = d.provenance ? `${d.provenance.source.publisher}, ${d.provenance.dataset.name} (retrieved ${d.provenance.version.retrieved_at})` : undefined;
  const years = d.years.slice().reverse();
  const end = ["residential", "commercial", "industrial", "transportation", "electric-power"];

  return (
    <div className="space-y-5">
      <Card className="no-print">
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          <Select label="Year" value={d.year} onChange={(v) => set({ year: v })} options={years.map((y) => ({ value: y, label: y }))} />
          <Select label="Detail" value={s.min || "10"} onChange={(v) => set({ min: v })} options={THRESHOLDS.map(([value, label]) => ({ value, label }))} />
        </div>
        <p className="mt-3 text-sm text-muted">Select a link or node and use the table view for exact values. Years are listed only when every core series is published for that year.</p>
      </Card>

      <Card>
        <CardTitle sub={`United States, ${d.year}, ${d.unit}. Link widths are proportional to published values.`}>U.S. energy flow, {d.year}</CardTitle>
        <SankeyChart title={`U.S. energy flow by source and end-use sector, ${d.year}`} unit={d.unit} nodes={nodes} links={links} height={560} source={src}
          description="Primary energy sources on the left, the electric power sector in the middle, end-use sectors and electrical system losses on the right." />
      </Card>

      <div className="grid gap-5 lg:grid-cols-2">
        <Card>
          <CardTitle sub="Total energy consumed by each end-use sector, including its share of electricity and electrical system losses, as published.">Sector totals, {d.year}</CardTitle>
          <table className="w-full text-sm">
            <caption className="sr-only">Total energy consumption by sector</caption>
            <thead><tr className="border-b border-line text-left text-muted"><th className="py-1.5 font-medium">Sector</th><th className="py-1.5 text-right font-medium">{d.unit}</th></tr></thead>
            <tbody>
              {end.map((k) => (
                <tr key={k} className="border-b border-line/60">
                  <td className="py-1.5">{k === "electric-power" ? "Electric power sector (primary energy input)" : d.nodes.find((n) => n.key === k)?.label ?? k}</td>
                  <td className="num py-1.5 text-right">{formatValue(d.totals[k] ?? null, d.unit, { compact: false })}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
        <Card>
          <CardTitle>How this diagram is built</CardTitle>
          <p className="text-sm">{d.method}</p>
          <p className="mt-2 text-sm text-muted">{d.note}</p>
          {d.missing.length > 0 && <p className="mt-2 text-sm"><Badge tone="caution">Not published for {d.year}</Badge> <span className="text-muted">{d.missing.join(", ")} — these links are omitted, not set to zero.</span></p>}
          {d.provenance && <p className="mt-3 text-sm"><span className="font-medium">Source. </span><a className="link" href={d.provenance.source.url} target="_blank" rel="noreferrer noopener">{d.provenance.source.name}</a>, {d.provenance.source.publisher}; dataset version {d.provenance.version.label}.</p>}
        </Card>
      </div>

      <Callout title="Related">For production, imports and exports see <Link className="link" href="/statistics">National Energy Statistics</Link> and <Link className="link" href="/trade">Energy Trade</Link>; for state-by-state consumption see the <Link className="link" href="/atlas">Geographic Atlas</Link>. The Lawrence Livermore National Laboratory publishes the well-known annual energy flow charts this explorer is modelled on; values here come directly from EIA tables and may differ slightly from those charts.</Callout>
    </div>
  );
}
