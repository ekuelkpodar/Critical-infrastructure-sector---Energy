import Link from "next/link";
import type { Metadata } from "next";
import { Badge, Callout, Card, CardTitle, SourceList } from "@atlas/ui";
import { SunburstChart } from "@/components/charts";
import { LinkCard } from "@/components/content";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { api } from "@/lib/api";
import { sourceLine } from "@/lib/series";

export const metadata: Metadata = { title: "Industry Ecosystem", description: "The structure of the energy sector: electric power, natural gas distribution, oil and gas extraction, coal mining, refining and pipelines, plus the wider ecosystem of services, markets and research." };

export default async function Ecosystem() {
  const d = await api<any>("/industries");
  const codes = new Set(d.industries.map((i: any) => i.code));
  const by = (parent: string | null) => d.industries.filter((i: any) => i.parent === parent);
  // Roots are the industries whose parent is not itself in the taxonomy (the sector spans several NAICS families).
  const roots = d.industries.filter((i: any) => !i.parent || !codes.has(i.parent));
  const tree = roots.map((g: any, n: number) => ({
    name: `${g.code} ${short(g.title)}`, slot: n, value: g.establishments ?? undefined,
    children: by(g.code).map((c: any) => ({ name: `${c.code} ${short(c.title)}`, value: c.establishments ?? undefined })).filter((c: any) => c.value),
  })).filter((g: any) => g.value);
  // A parent's value must equal the sum of its drawn children, or ECharts leaves a gap; let children define it when present.
  for (const g of tree) if (g.children.length) delete (g as any).value;
  return (
    <div className="space-y-6">
      <PageHeader title="Industry Ecosystem" crumbs={crumbsFor("/ecosystem")} badges={<><Badge tone="accent">NAICS 2022</Badge><Badge>{d.industries.length} energy industry categories</Badge><Badge>{d.ecosystem.length} wider ecosystem categories</Badge></>}
        description="The energy sector spans several NAICS families: electric power generation, transmission and distribution (2211), natural gas distribution (2212), oil and gas extraction (211), coal mining (2121), support activities, petroleum refining (324), pipelines (486) and petroleum terminals. The wider ecosystem adds services, equipment, markets and research classified elsewhere." />
      <Callout title="No single code is the whole sector">{d.note}</Callout>
      <div className="grid gap-5 xl:grid-cols-[minmax(0,1fr)_minmax(0,1fr)]">
        <Card>
          <CardTitle sub={`Inner ring: industry groups. Outer ring: industries with published counts. Sized by establishments, ${d.establishments_period}. Select a segment to zoom.`}>Energy industries by NAICS family</CardTitle>
          <SunburstChart title={`Energy industry structure by establishments, ${d.establishments_period}`} unit="establishments" height={430} data={tree} source={sourceLine(d.establishments_provenance)} />
          <p className="mt-2 text-xs text-muted">Only categories with a published national count are drawn; some detailed industries are not in the loaded extract.</p>
        </Card>
        <Card>
          <CardTitle sub={`${roots.length} NAICS families in the energy footprint`} action={<Link className="link text-sm" href="/industries">Full taxonomy</Link>}>Industry families</CardTitle>
          <ul className="divide-y divide-line">
            {roots.map((g: any) => (
              <li key={g.code} className="py-2.5">
                <Link href={`/industries/${g.code}`} className="group flex items-baseline gap-3">
                  <span className="num w-12 shrink-0 font-mono text-sm text-muted">{g.code}</span>
                  <span className="min-w-0 flex-1"><span className="font-medium group-hover:text-accent">{g.title}</span><span className="line-clamp-2 block text-sm text-muted">{g.description}</span></span>
                  <span className="num shrink-0 text-sm text-muted">{g.establishments != null ? g.establishments.toLocaleString() : "—"}</span>
                </Link>
              </li>
            ))}
          </ul>
        </Card>
      </div>
      <section aria-labelledby="wider">
        <h2 id="wider" className="text-lg font-semibold">The wider energy ecosystem</h2>
        <p className="mb-3 mt-1 max-w-[80ch] text-sm text-muted">Functional categories of the energy ecosystem - from generation and system operation to markets, services and research. Each profile lists the NAICS codes it is cross-referenced to.</p>
        <ul className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
          {d.ecosystem.map((e: any) => (
            <li key={e.slug}><LinkCard href={e.route} title={e.name} meta={e.crosswalk.slice(0, 4).map((c: any) => <Badge key={c.code} title={c.title}>NAICS {c.code}</Badge>)}>{e.summary}</LinkCard></li>
          ))}
        </ul>
      </section>
      <Card><SourceList sources={d.sources} /></Card>
    </div>
  );
}
const short = (t: string) => t.replace(/ (Manufacturing|Generation)$/, "").replace(/, and /g, " and ").replace(/^(.{34}).+$/, "$1…");
